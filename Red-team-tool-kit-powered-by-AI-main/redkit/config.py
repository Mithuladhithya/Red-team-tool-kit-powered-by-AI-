import os
import yaml
from pathlib import Path

# Define the base directory for RedKit's configuration and logs
REDKIT_DIR = Path.home() / '.redkit'
CONFIG_FILE = REDKIT_DIR / 'config.yml'
LOG_DIR = REDKIT_DIR / 'logs'

# Default configuration structure
DEFAULT_CONFIG = {
    'consent_given': False,
    'plugins': {
        'enabled': [],
        'disabled': []
    },
    'tools': {},
    'gemini_model': 'gemini-1.5-flash',
    'api_key_env_var': 'GEMINI_API_KEY'
}

def ensure_redkit_dir():
    """Ensures that the ~/.redkit directory and its subdirectories exist."""
    REDKIT_DIR.mkdir(exist_ok=True)
    LOG_DIR.mkdir(exist_ok=True)

def load_config():
    """Loads the configuration from the YAML file. Returns default config if not found."""
    ensure_redkit_dir()
    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG
    
    with open(CONFIG_FILE, 'r') as f:
        try:
            config = yaml.safe_load(f)
            # Ensure all keys from default_config are present
            for key, value in DEFAULT_CONFIG.items():
                if key not in config:
                    config[key] = value
            return config
        except yaml.YAMLError:
            return DEFAULT_CONFIG

def save_config(config):
    """Saves the given configuration dictionary to the YAML file."""
    ensure_redkit_dir()
    with open(CONFIG_FILE, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

def check_consent(console):
    """Checks if the user has given consent. If not, prompts for it."""
    config = load_config()
    if config.get('consent_given'):
        return True

    console.print("[bold yellow]Ethical Use and Legal Disclaimer[/bold yellow]")
    console.print("This tool is intended for authorized and ethical use only.")
    console.print("By using RedKit, you agree to only use it on systems for which you have explicit, written permission.")
    console.print("Any unauthorized or malicious use is strictly prohibited.")
    
    response = input("\nTo continue, please type 'I AGREE': ")
    
    if response.strip() == 'I AGREE':
        config['consent_given'] = True
        save_config(config)
        console.print("[green]Thank you. Consent recorded.[/green]")
        return True
    else:
        console.print("[bold red]Consent not given. Exiting.[/bold red]")
        return False
