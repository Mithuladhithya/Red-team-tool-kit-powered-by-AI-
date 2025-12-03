import importlib.util
import sys
from pathlib import Path

class PluginManager:
    """Manages the discovery and loading of plugins."""
    def __init__(self, plugin_dir='plugins'):
        self.plugin_dir = Path(plugin_dir)
        self.plugins = {}

    def discover_plugins(self, config):
        """Discovers and loads all valid plugins from the plugin directory."""
        enabled_plugins = config.get('plugins', {}).get('enabled', [])
        disabled_plugins = config.get('plugins', {}).get('disabled', [])

        for plugin_path in self.plugin_dir.glob('*.py'):
            if plugin_path.name == '__init__.py':
                continue

            module_name = plugin_path.stem

            # If the plugin is not in either enabled or disabled list, add it to enabled by default.
            if module_name not in enabled_plugins and module_name not in disabled_plugins:
                enabled_plugins.append(module_name)

            if module_name in enabled_plugins:
                try:
                    self._load_plugin(plugin_path, module_name)
                except Exception as e:
                    print(f"Error loading plugin {module_name}: {e}")
        
        # Update the config object with the potentially modified enabled_plugins list
        config['plugins']['enabled'] = enabled_plugins
        return config

    def _load_plugin(self, plugin_path, module_name):
        """Loads a single plugin module and instantiates its Tool class."""
        spec = importlib.util.spec_from_file_location(module_name, plugin_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        if hasattr(module, 'Tool'):
            self.plugins[module_name] = module.Tool()
        else:
            raise AttributeError(f"Plugin {module_name} does not have a 'Tool' class.")

    def get_tools(self):
        """Returns a dictionary of loaded tool instances."""
        return self.plugins
