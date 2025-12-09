# import json
# import os
# class ConfigManager:
#     """Manages simulator configuration"""
    
#     DEFAULT_CONFIG = {
#         'simulation': {
#             'default_duration': 60,
#             'update_interval': 100,
#             'animation_speed': 1.0
#         },
#         'dining_philosophers': {
#             'num_philosophers': 5,
#             'sync_method': 'resource_hierarchy',
#             'think_time_min': 0.5,
#             'think_time_max': 2.0,
#             'eat_time_min': 0.5,
#             'eat_time_max': 1.5
#         },
#         'producer_consumer': {
#             'num_producers': 2,
#             'num_consumers': 2,
#             'buffer_size': 5,
#             'production_rate': 1.0,
#             'consumption_rate': 1.0
#         },
#         'readers_writers': {
#             'num_readers': 3,
#             'num_writers': 2,
#             'read_time_min': 0.5,
#             'read_time_max': 1.5,
#             'write_time_min': 0.5,
#             'write_time_max': 1.5
#         },
#         'gui': {
#             'theme': 'dark',
#             'window_width': 1400,
#             'window_height': 900,
#             'show_statistics': True,
#             'show_logs': True
#         },
#         'logging': {
#             'level': 'INFO',
#             'file': 'logs/simulation.log',
#             'max_size_mb': 10
#         }
#     }
    
#     def __init__(self, config_file='config.json'):
#         self.config_file = config_file
#         self.config = self.DEFAULT_CONFIG.copy()
#         self.load_config()
    
#     def load_config(self):
#         """Load configuration from file"""
#         if os.path.exists(self.config_file):
#             try:
#                 with open(self.config_file, 'r') as f:
#                     loaded_config = json.load(f)
#                     # Merge with defaults
#                     self._merge_config(loaded_config)
#             except Exception as e:
#                 print(f"Error loading config: {e}, using defaults")
    
#     def _merge_config(self, loaded_config):
#         """Merge loaded config with defaults"""
#         for section, values in loaded_config.items():
#             if section in self.config:
#                 if isinstance(values, dict):
#                     self.config[section].update(values)
#                 else:
#                     self.config[section] = values
    
#     def save_config(self):
#         """Save configuration to file"""
#         try:
#             with open(self.config_file, 'w') as f:
#                 json.dump(self.config, f, indent=4)
#         except Exception as e:
#             print(f"Error saving config: {e}")
    
#     def get(self, section, key=None, default=None):
#         """Get configuration value"""
#         if key is None:
#             return self.config.get(section, default)
#         return self.config.get(section, {}).get(key, default)
    
#     def set(self, section, key, value):
#         """Set configuration value"""
#         if section not in self.config:
#             self.config[section] = {}
#         self.config[section][key] = value
    
#     def reset_to_defaults(self):
#         """Reset configuration to defaults"""
#         self.config = self.DEFAULT_CONFIG.copy()
#         self.save_config()

