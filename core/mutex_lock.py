"""
Mutex Lock Algorithm Implementation
Demonstrates basic mutual exclusion using locks
"""
import threading
import time
import random
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base_algorithm import BaseAlgorithm

class MutexProcess(threading.Thread):
    """Process that uses mutex for critical section access"""
    def __init__(self, process_id: int, mutex: threading.Lock, algorithm: 'MutexLock'):
        super().__init__()
        self.process_id = process_id
        self.mutex = mutex
        self.algorithm = algorithm
        self.running = True
        self.critical_section_count = 0
        self.daemon = True
        
    def run(self):
        """Main process loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                # Non-critical section
                self.non_critical_section()
                
                # Try to enter critical section
                self.enter_critical_section()
                
                # Critical section
                self.critical_section()
                
                # Exit critical section
                self.exit_critical_section()
            else:
                time.sleep(0.1)
    
    def non_critical_section(self):
        """Execute non-critical section"""
        self.algorithm.update_state(self.process_id, "NON_CRITICAL", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} in non-critical section")
        time.sleep(random.uniform(0.5, 2.0))
    
    def enter_critical_section(self):
        """Request entry to critical section"""
        self.algorithm.update_state(self.process_id, "REQUESTING", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} requesting critical section")
        
        # Acquire mutex (blocking)
        self.mutex.acquire()
        self.algorithm.log(f"Process {self.process_id} acquired mutex")
    
    def critical_section(self):
        """Execute critical section"""
        self.algorithm.update_state(self.process_id, "CRITICAL", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} entered critical section")
        
        # Simulate work in critical section
        self.critical_section_count += 1
        time.sleep(random.uniform(0.5, 1.5))
        
        self.algorithm.log(f"Process {self.process_id} leaving critical section")
    
    def exit_critical_section(self):
        """Exit critical section"""
        self.mutex.release()
        self.algorithm.log(f"Process {self.process_id} released mutex")
    
    def stop(self):
        """Stop the process"""
        self.running = False

class MutexLock(BaseAlgorithm):
    """Mutex Lock Algorithm Simulator"""
    
    def __init__(self):
        super().__init__("Mutex Lock")
        self.num_processes = 3
        self.processes: List[MutexProcess] = []
        self.mutex = None
        
    def initialize(self, num_processes: int = 3):
        """Initialize the mutex algorithm"""
        self.num_processes = num_processes
        self.reset()
        
    def start(self):
        """Start the simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        # Create mutex
        self.mutex = threading.Lock()
        
        # Create processes
        self.processes = []
        for i in range(self.num_processes):
            process = MutexProcess(i, self.mutex, self)
            self.processes.append(process)
            process.start()
        
        self.log(f"Started {self.num_processes} processes with Mutex Lock")
    
    def stop(self):
        """Stop the simulation"""
        self.running = False
        for process in self.processes:
            process.stop()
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
        self.mutex = None
        self.running = False
        self.paused = False
    
    def get_statistics(self) -> dict:
        """Get current statistics"""
        stats = super().get_statistics()
        stats.update({
            'num_processes': self.num_processes,
            'critical_section_counts': [p.critical_section_count for p in self.processes],
            'total_entries': sum(p.critical_section_count for p in self.processes)
        })
        return stats