# import threading
# from enum import Enum
# from typing import Dict, Any
# from datetime import datetime
# from utils.logger import SimulatorLogger
# from utils.config_manager import ConfigManager
# class ThreadState(Enum):
#     """Enumeration of thread states"""
#     IDLE = "IDLE"
#     THINKING = "THINKING"
#     HUNGRY = "HUNGRY"
#     EATING = "EATING"
#     WAITING = "WAITING"
#     REQUESTING = "REQUESTING"
#     CRITICAL = "CRITICAL"
#     NON_CRITICAL = "NON_CRITICAL"
#     BLOCKED = "BLOCKED"
#     READING = "READING"
#     WRITING = "WRITING"
#     PRODUCING = "PRODUCING"
#     CONSUMING = "CONSUMING"
#     SLEEPING = "SLEEPING"
#     AWAKE = "AWAKE"
#     CUTTING = "CUTTING"
#     GETTING_HAIRCUT = "GETTING_HAIRCUT"
#     ARRIVING = "ARRIVING"
#     LEAVING = "LEAVING"
#     REJECTED = "REJECTED"
#     USING = "USING"

# class ThreadStateManager:
#     """Manages thread states and transitions"""
    
#     def __init__(self):
#         self.states: Dict[int, ThreadState] = {}
#         self.history: Dict[int, list] = {}
#         self.transitions: Dict[int, int] = {}
    
#     def set_state(self, thread_id: int, state: ThreadState):
#         """Set thread state"""
#         old_state = self.states.get(thread_id)
#         self.states[thread_id] = state
        
#         # Record history
#         if thread_id not in self.history:
#             self.history[thread_id] = []
        
#         self.history[thread_id].append({
#             'state': state,
#             'timestamp': datetime.now(),
#             'previous': old_state
#         })
        
#         # Count transitions
#         self.transitions[thread_id] = self.transitions.get(thread_id, 0) + 1
    
#     def get_state(self, thread_id: int) -> ThreadState:
#         """Get current thread state"""
#         return self.states.get(thread_id, ThreadState.IDLE)
    
#     def get_history(self, thread_id: int) -> list:
#         """Get state history for thread"""
#         return self.history.get(thread_id, [])
    
#     def get_transition_count(self, thread_id: int) -> int:
#         """Get number of state transitions"""
#         return self.transitions.get(thread_id, 0)
    
#     def get_all_states(self) -> Dict[int, ThreadState]:
#         """Get all thread states"""
#         return self.states.copy()
    
#     def clear(self):
#         """Clear all state data"""
#         self.states.clear()
#         self.history.clear()
#         self.transitions.clear()
    
#     def get_statistics(self) -> Dict[str, Any]:
#         """Get state statistics"""
#         stats = {
#             'total_threads': len(self.states),
#             'state_counts': {},
#             'total_transitions': sum(self.transitions.values()),
#             'avg_transitions': 0
#         }
        
#         # Count states
#         for state in self.states.values():
#             state_name = state.value
#             stats['state_counts'][state_name] = stats['state_counts'].get(state_name, 0) + 1
        
#         # Average transitions
#         if self.transitions:
#             stats['avg_transitions'] = sum(self.transitions.values()) / len(self.transitions)
        
#         return stats

# def get_state_color_code(state: ThreadState) -> str:
#     """Get color code for visualization based on state"""
#     color_map = {
#         ThreadState.IDLE: '#808080',
#         ThreadState.THINKING: '#4a90e2',
#         ThreadState.HUNGRY: '#f5a623',
#         ThreadState.EATING: '#7ed321',
#         ThreadState.WAITING: '#d0021b',
#         ThreadState.REQUESTING: '#f5a623',
#         ThreadState.CRITICAL: '#7ed321',
#         ThreadState.NON_CRITICAL: '#4a90e2',
#         ThreadState.BLOCKED: '#d0021b',
#         ThreadState.READING: '#7ed321',
#         ThreadState.WRITING: '#f5a623',
#         ThreadState.PRODUCING: '#4a90e2',
#         ThreadState.CONSUMING: '#e24a90',
#         ThreadState.SLEEPING: '#808080',
#         ThreadState.AWAKE: '#7ed321',
#         ThreadState.CUTTING: '#f5a623',
#         ThreadState.GETTING_HAIRCUT: '#7ed321',
#         ThreadState.ARRIVING: '#4a90e2',
#         ThreadState.LEAVING: '#808080',
#         ThreadState.REJECTED: '#d0021b',
#         ThreadState.USING: '#7ed321'
#     }
#     return color_map.get(state, '#808080')

# # Example usage functions

# def create_logger(name="SyncSimulator"):
#     """Create and return a logger instance"""
#     return SimulatorLogger(name)

# def create_config_manager():
#     """Create and return a config manager instance"""
#     return ConfigManager()

# def create_state_manager():
#     """Create and return a state manager instance"""
#     return ThreadStateManager()
