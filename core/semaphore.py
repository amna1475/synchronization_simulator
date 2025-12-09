import threading
import time
import random
from typing import List
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from core.base_algorithm import BaseAlgorithm
except ImportError:
    from base_algorithm import BaseAlgorithm

class SemaphoreProcess(threading.Thread):
    """
    Process that uses semaphore for resource access
    
    Each process tries to acquire a resource (semaphore count),
    uses it, then releases it.
    """
    
    def __init__(self, process_id: int, semaphore: threading.Semaphore, 
                 algorithm: 'SemaphoreAlgorithm'):
        super().__init__()
        self.process_id = process_id
        self.semaphore = semaphore
        self.algorithm = algorithm
        self.running = True
        self.resource_access_count = 0
        self.daemon = True  # Thread dies when main program exits
        
    def run(self):
        """Main process loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:     #running process
                # Wait/Think before requesting resource
                self.wait_state()
                
                # Try to acquire resource
                self.acquire_resource()
                
                # Use the resource
                self.use_resource()
                
                # Release resource
                self.release_resource()
            else:
                time.sleep(0.1)  # Sleep while paused
    
    def wait_state(self):
        """Process is waiting/thinking before requesting resource"""
        self.algorithm.update_state(self.process_id, "WAITING", {
            'count': self.resource_access_count,
            'type': 'process'
        })
        
        # Random wait time
        wait_time = random.uniform(0.5, 2.0)
        time.sleep(wait_time)
    
    def acquire_resource(self):
        """Acquire resource using semaphore (P operation / wait)"""
        self.algorithm.update_state(self.process_id, "REQUESTING", {
            'count': self.resource_access_count,
            'type': 'process'
        })
        
        self.algorithm.log(f"Process {self.process_id} requesting resource")
        
        # P operation (acquire/wait) - blocks if semaphore is 0
        self.semaphore.acquire()
        
        # Update semaphore display
        self.algorithm.decrement_semaphore()
        
        self.algorithm.log(f"Process {self.process_id} acquired resource (Available: {self.algorithm.semaphore_value}/{self.algorithm.max_resources})")
    
    def use_resource(self):
        """Use the acquired resource"""
        self.algorithm.update_state(self.process_id, "USING", {
            'count': self.resource_access_count,
            'type': 'process'
        })
        
        self.algorithm.log(f"Process {self.process_id} using resource")
        
        # Increment access count
        self.resource_access_count += 1
        
        # Simulate resource usage
        usage_time = random.uniform(0.5, 1.5)
        time.sleep(usage_time)
        
        self.algorithm.log(f"Process {self.process_id} finished using resource")
    
    def release_resource(self):
        """Release the resource (V operation / signal)"""
        # V operation (release/signal)
        self.semaphore.release()
        
        # Update semaphore display
        self.algorithm.increment_semaphore()
        
        self.algorithm.log(f"Process {self.process_id} released resource (Available: {self.algorithm.semaphore_value}/{self.algorithm.max_resources})")
    
    def stop(self):
        """Stop the process thread"""
        self.running = False

class SemaphoreAlgorithm(BaseAlgorithm):
    """
    Counting Semaphore Algorithm Simulator
    
    Demonstrates how semaphores control access to limited resources.
    A counting semaphore maintains a count of available resources.
    
    Key Concepts:
    - P operation (wait/acquire): Decrements count, blocks if 0
    - V operation (signal/release): Increments count
    - Prevents more than N processes from accessing resources simultaneously
    """
    
    def __init__(self):
        super().__init__("Semaphore")
        
        # Configuration
        self.num_processes = 5
        self.max_resources = 3
        
        # State
        self.processes: List[SemaphoreProcess] = []
        self.semaphore = None
        self.semaphore_value = 0
        self.semaphore_lock = threading.Lock()
        
    def initialize(self, num_processes: int = 5, max_resources: int = 3):
        """
        Initialize the semaphore algorithm
        
        Args:
            num_processes: Number of processes competing for resources
            max_resources: Maximum number of simultaneous resource accesses
        """
        self.num_processes = num_processes
        self.max_resources = max_resources
        self.semaphore_value = max_resources
        self.reset()
        
        self.log(f"Initialized with {num_processes} processes, {max_resources} resources")
        
    def start(self):
        """Start the semaphore simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        # Create counting semaphore
        self.semaphore = threading.Semaphore(self.max_resources)
        self.semaphore_value = self.max_resources
        
        # Create processes
        self.processes = []
        for i in range(self.num_processes):
            process = SemaphoreProcess(i, self.semaphore, self)
            self.processes.append(process)
            process.start()
        
        self.log(f"Started {self.num_processes} processes with Semaphore (max resources: {self.max_resources})")
    
    def stop(self):
        """Stop the simulation"""
        if not self.running:
            return
            
        self.running = False
        
        # Stop all processes
        for process in self.processes:
            process.stop()
        
        # Wait for threads to finish
        time.sleep(0.5)
        
        self.log("Simulation stopped")
    
    def pause(self):
        """Pause the simulation"""
        self.paused = True
        self.log("Simulation paused")
    
    def resume(self):
        """Resume the simulation"""
        self.paused = False
        self.log("Simulation resumed")
    
    def reset(self):
        """Reset the simulation"""
        self.stop()
        self.processes = []
        self.semaphore = None
        self.semaphore_value = self.max_resources
        self.running = False
        self.paused = False
    
    def decrement_semaphore(self):
        """Decrement semaphore value (for display tracking)"""
        with self.semaphore_lock:
            self.semaphore_value -= 1
            self.update_semaphore_display()
    
    def increment_semaphore(self):
        """Increment semaphore value (for display tracking)"""
        with self.semaphore_lock:
            self.semaphore_value += 1
            self.update_semaphore_display()
    
    def update_semaphore_display(self):
        """Update semaphore value in GUI"""
        if self.state_callback:
            self.state_callback(-1, "SEMAPHORE_UPDATE", {
                'value': self.semaphore_value,
                'max': self.max_resources,
                'in_use': self.max_resources - self.semaphore_value
            })
    
    def get_statistics(self) -> dict:
        """Get current statistics"""
        stats = super().get_statistics()
        
        stats.update({
            'num_processes': self.num_processes,
            'max_resources': self.max_resources,
            'current_available': self.semaphore_value,
            'resources_in_use': self.max_resources - self.semaphore_value,
            'resource_access_counts': [p.resource_access_count for p in self.processes],
            'total_accesses': sum(p.resource_access_count for p in self.processes)
        })
        
        return stats


# Example usage
if __name__ == "__main__":
    print("=== Semaphore Algorithm Demo ===\n")
    
    # Create algorithm
    algo = SemaphoreAlgorithm()
    
    # Set up logging
    algo.set_log_callback(lambda msg: print(msg))
    
    # Initialize with 5 processes, 3 resources
    algo.initialize(num_processes=5, max_resources=3)
    
    # Start simulation
    algo.start()
    
    print("\nRunning for 10 seconds...\n")
    time.sleep(10)
    
    # Stop simulation
    algo.stop()
    
    # Print statistics
    print("\n=== Statistics ===")
    stats = algo.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    print("\n✅ Demo complete!")