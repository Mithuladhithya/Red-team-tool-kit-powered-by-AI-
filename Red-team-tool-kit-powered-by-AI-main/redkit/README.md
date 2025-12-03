# RedKit - AI-Enabled Red Team Toolkit

RedKit is a modular and extensible CLI toolkit for offensive security professionals, designed to streamline common red team operations. It provides a clean, menu-driven interface to a variety of security tools, managed through a simple plugin architecture.

**Author**: Gemini
**Version**: 0.1.0

---

## ⚠️ Ethical Use and Legal Disclaimer

**This tool is intended for authorized and ethical use only.**

By using RedKit, you agree that you will only use it on systems for which you have explicit, written permission from the system owner. Any unauthorized or malicious use of this software is strictly prohibited and illegal.

The developers of RedKit are not responsible for any damage or legal consequences resulting from the misuse of this tool. The responsibility lies entirely with the user.

### Resources for Ethical Hacking

- [Offensive Security Certified Professional (OSCP)](https://www.offensive-security.com/pwk-oscp/)
- [SANS Institute - Penetration Testing](https://www.sans.org/pen-testing/)
- [Hack The Box](https://www.hackthebox.eu/)

---

## Features

- **Menu-Driven Interface**: Simple, numbered menus for easy navigation and tool execution.
- **Plugin Architecture**: Dynamically discover and manage tools as individual Python plugins.
- **Multiple Execution Modes**: `run` (execute), `dry-run` (preview command), and `config` (manage settings).
- **Flexible Selection**: Run single tools, comma-separated lists (`1,3`), or ranges (`2-5`).
- **Safety First**: First-run disclaimer, root privilege warnings, and command timeouts.
- **Configuration Management**: Central YAML configuration file (`~/.redkit/config.yml`).
- **Logging**: Detailed logs of all operations stored in `~/.redkit/logs/redkit.log`.
- **Rich UI**: Colored output and progress indicators (with fallback for basic terminals).

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-repo/redkit.git
    cd redkit
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: .\venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run RedKit:**
    ```bash
    python -m redkit
    ```

On the first run, you will be prompted to accept the legal disclaimer.

## Usage

Navigate the menus by entering the corresponding number. You can select multiple tools or use special commands.

- `1`: Select tool #1.
- `1,3`: Run tool #1 and then tool #3.
- `1-3`: Run tools #1, #2, and #3.
- `all`: Run all tools in the current menu.
- `dry-run 1`: Show the command for tool #1 without running it.
- `config 1`: View or edit the configuration for tool #1.
- `h` or `?`: Display help for selection syntax.
- `b`: Go back to the previous menu.
- `0`: Exit RedKit.

### Lifecycle Commands

RedKit includes commands for managing plugins:

- `list`: List all available plugins.
- `install <plugin_name>`: Install dependencies for a plugin.
- `uninstall <plugin_name>`: Remove a plugin.
- `enable <plugin_name>`: Enable a disabled plugin.
- `disable <plugin_name>`: Disable an enabled plugin.

## Configuration

RedKit stores its configuration in `~/.redkit/config.yml`. This file includes your consent to the disclaimer, enabled/disabled plugins, and tool-specific settings.

Example `config.yml`:

```yaml
consent_given: true
plugins:
  enabled:
    - nmap_tool
    - subdomain_enum
  disabled:
    - gnss_jam_simulator
tools:
  nmap:
    default_ports: '--top-ports 20'
    default_scripts: 'vuln'
```

## Creating a Plugin

To add a new tool to RedKit, create a Python file in the `plugins/` directory.

1.  **Create the file**: `plugins/my_new_tool.py`
2.  **Implement the `Tool` class**:

```python
# plugins/my_new_tool.py

class Tool:
    def __init__(self):
        self.name = "My New Tool"
        self.description = "A brief description of what this tool does."

        # Set to True if the tool requires root/administrator privileges
        self.requires_root = False

        # Instructions for installing the underlying tool (e.g., via apt, go install)
        self.install_instructions = "No installation required."

    def run(self, mode, args, config, logger):
        '''
        The main entry point for the tool.

        Args:
            mode (str): 'run', 'dry-run', or 'config'.
            args (list): Command-line arguments for the tool.
            config (dict): The tool's specific configuration from config.yml.
            logger: The application logger.
        '''
        if mode == 'dry-run':
            print("Dry run: This is where the command would be shown.")
            return

        if mode == 'run':
            print("Running the tool...")
            # Use subprocess.run() to execute your command here
            logger.info(f"Successfully ran {self.name}")

        elif mode == 'config':
            print(f"Current config for {self.name}: {config}")
            # Here you could implement logic to modify the config

```

RedKit will automatically discover and load the plugin the next time it starts.

## Tab Completion (Optional)

For shells like Bash or Zsh, you can set up tab completion to autocomplete commands and plugin names. Add the following to your `.bashrc` or `.zshrc` file (requires `argcomplete`):

```bash
# eval "$(register-python-argcomplete redkit)"
# (Note: This requires more advanced integration with argcomplete in the CLI entrypoint)
```

---
*This project was generated by an AI assistant and should be reviewed before use.*