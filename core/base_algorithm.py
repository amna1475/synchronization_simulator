"""
Base Algorithm Class for All Synchronization Mechanisms
This is the foundation class that all algorithms inherit from
"""
from abc import ABC, abstractmethod
from typing import Callable, Optional, Dict, Any
import time
import threading

class BaseAlgorithm(ABC):
    """
    Abstract base class for all synchronization algorithms
    
    All synchronization algorithms (Mutex, Semaphore, Peterson's, etc.)
    must inherit from this class and implement the abstract methods.
    """
    
    def __init__(self, name: str):
        """
        Initialize the base algorithm
        
        Args:
            name: Name of the algorithm (e.g., "Dining Philosophers", "Mutex")
        """
        self.name = name
        self.running = False
        self.paused = False
        self.start_time = None
        
        # Callbacks for communication with GUI
        self.log_callback: Optional[Callable[[str], None]] = None
        self.state_callback: Optional[Callable[[int, str, Dict], None]] = None
        
        # Thread safety
        self.lock = threading.Lock()
        
    @abstractmethod
    def initialize(self, **kwargs):
        """
        Initialize the algorithm with parameters
        
        This method should set up all necessary data structures,
        synchronization primitives, and configuration.
        
        Args:
            **kwargs: Algorithm-specific parameters
        """
        pass
    
    @abstractmethod
    def start(self):
        """
        Start the algorithm execution
        
        This should create and start all threads/processes needed
        for the simulation.
        """
        pass
    
    @abstractmethod
    def stop(self):
        """
        Stop the algorithm execution
        
        This should gracefully stop all threads and clean up resources.
        """
        pass
    
    @abstractmethod
    def pause(self):
        """
        Pause the algorithm execution
        
        Threads should check self.paused and wait when True.
        """
        pass
    
    @abstractmethod
    def resume(self):
        """
        Resume the algorithm execution after pause
        """
        pass
    
    @abstractmethod
    def reset(self):
        """
        Reset the algorithm to initial state
        
        This should stop execution and clear all state.
        """
        pass
    
    def set_log_callback(self, callback: Callable[[str], None]):
        """
        Set callback function for logging events
        
        Args:
            callback: Function that takes a string message
        """
        self.log_callback = callback
    
    def set_state_callback(self, callback: Callable[[int, str, Dict], None]):
        """
        Set callback function for state changes
        
        Args:
            callback: Function that takes (entity_id, state, extra_info)
        """
        self.state_callback = callback
    
    def log(self, message: str, level: str = "INFO"):
        """
        Log a message
        
        Args:
            message: The message to log
            level: Log level (INFO, WARNING, ERROR, DEBUG)
        """
        if self.log_callback:
            timestamp = time.time() - self.start_time if self.start_time else 0
            formatted_message = f"[{timestamp:.2f}s] [{level}] {message}"
            self.log_callback(formatted_message)
    
    def update_state(self, entity_id: int, state: str, extra_info: Dict[str, Any] = None):
        """
        Update entity state and notify GUI
        
        Args:
            entity_id: ID of the entity (process, philosopher, etc.)
            state: New state (THINKING, EATING, WAITING, etc.)
            extra_info: Additional information as dictionary
        """
        if self.state_callback:
            self.state_callback(entity_id, state, extra_info or {})
    
    def is_running(self) -> bool:
        """Check if algorithm is currently running"""
        return self.running and not self.paused
    
    def is_paused(self) -> bool:
        """Check if algorithm is paused"""
        return self.paused
    
    def get_elapsed_time(self) -> float:
        """Get elapsed time since start in seconds"""
        if self.start_time:
            return time.time() - self.start_time
        return 0.0
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get current statistics
        
        Returns:
            Dictionary with statistics (must be JSON-serializable)
        """
        return {
            'algorithm_name': self.name,
            'running': self.running,
            'paused': self.paused,
            'elapsed_time': self.get_elapsed_time()
        }
    
    def __str__(self):
        """String representation"""
        return f"{self.name} Algorithm"
    
    def __repr__(self):
        """Debug representation"""
        return f"<{self.__class__.__name__}(name='{self.name}', running={self.running})>"