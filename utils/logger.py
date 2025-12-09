# import logging
# import json
# import os
# from datetime import datetime
# from enum import Enum
# from typing import Dict, Any

# # ============= logger.py =============

# class SimulatorLogger:
#     """Enhanced logger for simulation events"""
    
#     def __init__(self, name="SyncSimulator", log_file="logs/simulation.log"):
#         self.name = name
#         self.log_file = log_file
        
#         # Create logs directory if it doesn't exist
#         os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
#         # Configure logger
#         self.logger = logging.getLogger(name)
#         self.logger.setLevel(logging.DEBUG)
        
#         # File handler
#         file_handler = logging.FileHandler(log_file)
#         file_handler.setLevel(logging.DEBUG)
        
#         # Console handler
#         console_handler = logging.StreamHandler()
#         console_handler.setLevel(logging.INFO)
        
#         # Formatter
#         formatter = logging.Formatter(
#             '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#             datefmt='%Y-%m-%d %H:%M:%S'
#         )
        
#         file_handler.setFormatter(formatter)
#         console_handler.setFormatter(formatter)
        
#         # Add handlers
#         self.logger.addHandler(file_handler)
#         self.logger.addHandler(console_handler)
    
#     def debug(self, message):
#         """Log debug message"""
#         self.logger.debug(message)
    
#     def info(self, message):
#         """Log info message"""
#         self.logger.info(message)
    
#     def warning(self, message):
#         """Log warning message"""
#         self.logger.warning(message)
    
#     def error(self, message):
#         """Log error message"""
#         self.logger.error(message)
    
#     def critical(self, message):
#         """Log critical message"""
#         self.logger.critical(message)
    
#     def log_event(self, event_type, entity_id, state, details=""):
#         """Log a simulation event"""
#         message = f"[{event_type}] Entity {entity_id} -> {state}"
#         if details:
#             message += f" | {details}"
#         self.info(message)
    
#     def log_state_transition(self, entity_id, old_state, new_state):
#         """Log state transition"""
#         self.info(f"Entity {entity_id}: {old_state} -> {new_state}")
    
#     def clear_log(self):
#         """Clear the log file"""
#         with open(self.log_file, 'w') as f:
#             f.write("")

