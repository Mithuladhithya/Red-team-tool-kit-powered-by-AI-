
print("Running modified app.py")
import secrets
import subprocess
import secrets
import subprocess
from flask import Flask, render_template_string, request, flash, redirect, url_for, session, jsonify
import ipaddress
from urllib.parse import urlparse
from pathlib import Path

# RedKit imports
from redkit.plugin_manager import PluginManager
from redkit.config import load_config, save_config
from redkit.logger import setup_logger
from redkit.ai_agent import AIAgent # Import the new AIAgent

# Initialize RedKit components
redkit_logger = setup_logger()
redkit_config = load_config()
package_root = Path(__file__).parent / 'redkit' / 'redkit' # Adjust path to redkit/redkit
plugin_dir = package_root.parent / 'plugins' # Path to redkit/plugins
redkit_plugin_manager = PluginManager(plugin_dir=plugin_dir)
redkit_config = redkit_plugin_manager.discover_plugins(redkit_config)
save_config(redkit_config) # Save config in case new plugins were added

redkit_ai_agent = AIAgent(plugin_manager=redkit_plugin_manager)

def validate_target(target: str) -> dict:
    """Validates if the target is a valid IP address or URL."""
    try:
        ipaddress.ip_address(target)
        return {"status": "success", "type": "ip", "value": target}
    except ValueError:
        pass

    try:
        result = urlparse(target)
        if all([result.scheme, result.netloc]):
            return {"status": "success", "type": "url", "value": target}
    except ValueError:
        pass

    return {"status": "error", "message": "Invalid target: Must be a valid IP or URL."}

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)


HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">
  <title>Defensive Utility</title>
  <link rel="stylesheet" href="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css">
</head>
<body>
  <div class="container mt-5">
    <h1 class="text-center">Defensive Utility</h1>
    <div class="row justify-content-center mt-4">
      <div class="col-md-8">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            {% for category, message in messages %}
              <div class="alert alert-{{ category }}">{{ message }}</div>
            {% endfor %}
          {% endif %}
        {% endwith %}
        <div class="card">
          <div class="card-body">
            <form method="post" action="{{ url_for('index') }}">
              <div class="form-group">
                <label for="target">Target IP or URL</label>
                <input type="text" class="form-control" id="target" name="target" required value="{{ session.get('target', '') }}">
              </div>
              <div class="form-group">
                <label for="auth">Authorization Phrase</label>
                <input type="password" class="form-control" id="auth" name="auth" required>
                <small class="form-text text-muted">Enter the required authorization phrase.</small>
              </div>
              <button type="submit" name="action" value="validate" class="btn btn-primary btn-block">Validate Target</button>
            </form>
          </div>
        </div>

        {% if session.get('target') %}
        <div class="card mt-4">
          <div class="card-body">
            <h5 class="card-title">Run a Tool</h5>
            <form method="post" action="{{ url_for('run_tool') }}">
              <div class="form-group">
                <label for="tool">Select Tool</label>
                <select class="form-control" id="tool" name="tool">
                  {% for tool in tools %}
                    <option value="{{ tool }}">{{ tool }}</option>
                  {% endfor %}
                </select>
              </div>
              <button type="submit" class="btn btn-success btn-block">Run Tool</button>
            </form>
          </div>
        </div>
        {% endif %}

        {% if tool_output %}
        <div class="card mt-4">
          <div class="card-body">
            <h5 class="card-title">Tool Output</h5>
            <pre>{{ tool_output }}</pre>
          </div>
        </div>
        {% endif %}
      </div>
    </div>
  </div>
</body>
</html>
"""

def run_redkit_tool(tool_name, target):
    """Runs a RedKit tool and returns the output."""
    command = ["python", "-m", "redkit.redkit", tool_name, "--target", target]
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error running tool: {e}\n{e.stderr}"
    except FileNotFoundError:
        return "Error: The 'python' command was not found. Make sure Python is in your PATH."

@app.route("/", methods=["GET", "POST"])
def index():
    tool_output = session.pop('tool_output', None)
    if request.method == "POST":
        target = request.form.get("target")
        auth = request.form.get("auth")

        if not target or not auth:
            flash("Target and authorization phrase are required.", "danger")
            return redirect(url_for("index"))

        if auth != "I_HAVE_AUTHORIZATION":
            flash("Invalid authorization phrase.", "danger")
            return redirect(url_for("index"))

        validation_result = validate_target(target)

        if validation_result["status"] == "error":
            flash(validation_result["message"], "danger")
            session.pop('target', None)
        else:
            flash(f"Target accepted: {validation_result['value']}", "success")
            session['target'] = validation_result['value']
        
        return redirect(url_for("index"))

    tools = get_tool_names()
    return render_template_string(HTML_TEMPLATE, tools=tools, tool_output=tool_output)

@app.route("/run_tool", methods=["POST"])
def run_tool():
    target = session.get('target')
    if not target:
        flash("Target not set. Please validate a target first.", "danger")
        return redirect(url_for('index'))

    tool_name = request.form.get("tool")
    if not tool_name:
        flash("Please select a tool to run.", "danger")
        return redirect(url_for("index"))

    tool_output = run_redkit_tool(tool_name, target)
    session['tool_output'] = tool_output
    return redirect(url_for('index'))

@app.route("/run_ai_objective", methods=["POST"])
def run_ai_objective():
    data = request.get_json()
    objective = data.get("objective")

    if not objective:
        return jsonify({"status": "error", "message": "Objective is required"}), 400

    redkit_logger.info(f"Received AI objective: {objective}")
    try:
        result = redkit_ai_agent.execute_objective(objective)
        return jsonify(result)
    except Exception as e:
        redkit_logger.error(f"Error executing AI objective: {e}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
