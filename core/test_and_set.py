import threading
import time
import random
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base_algorithm import BaseAlgorithm
class TestAndSetLock:
    """Simulates hardware Test-and-Set instruction"""
    def __init__(self):
        self.lock_var = False
        self.hardware_lock = threading.Lock()  # Simulates atomic operation
    
    def test_and_set(self):
        """Atomic Test-and-Set operation"""
        with self.hardware_lock:  # Atomic execution
            old_value = self.lock_var
            self.lock_var = True
            return old_value

class TASProcess(threading.Thread):
    """Process using Test-and-Set"""
    def __init__(self, process_id: int, lock: TestAndSetLock, algorithm: 'TestAndSetAlgorithm'):
        super().__init__()
        self.process_id = process_id
        self.lock = lock
        self.algorithm = algorithm
        self.running = True
        self.critical_section_count = 0
        self.daemon = True
        
    def run(self):
        """Main process loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                self.non_critical_section()
                self.enter_critical_section()
                self.critical_section()
                self.exit_critical_section()
            else:
                time.sleep(0.1)
    
    def non_critical_section(self):
        """Non-critical section"""
        self.algorithm.update_state(self.process_id, "NON_CRITICAL", {
            'count': self.critical_section_count
        })
        time.sleep(random.uniform(0.5, 2.0))
    
    def enter_critical_section(self):
        """Acquire lock using Test-and-Set"""
        self.algorithm.update_state(self.process_id, "REQUESTING", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} requesting critical section")
        
        # Busy wait using Test-and-Set
        while self.lock.test_and_set():
            self.algorithm.update_state(self.process_id, "WAITING", {
                'count': self.critical_section_count
            })
            time.sleep(0.01)  # Small delay
        
        self.algorithm.log(f"Process {self.process_id} acquired lock via Test-and-Set")
    
    def critical_section(self):
        """Critical section"""
        self.algorithm.update_state(self.process_id, "CRITICAL", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} in critical section")
        
        self.critical_section_count += 1
        time.sleep(random.uniform(0.5, 1.5))
    
    def exit_critical_section(self):
        """Release lock"""
        self.lock.lock_var = False
        self.algorithm.log(f"Process {self.process_id} released lock")
    
    def stop(self):
        self.running = False

class TestAndSetAlgorithm(BaseAlgorithm):
    """Test-and-Set Algorithm Simulator"""
    
    def __init__(self):
        super().__init__("Test-and-Set")
        self.num_processes = 3
        self.processes: List[TASProcess] = []
        self.lock = None
        
    def initialize(self, num_processes: int = 3):
        """Initialize the algorithm"""
        self.num_processes = num_processes
        self.reset()
        
    def start(self):
        """Start the simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        self.lock = TestAndSetLock()
        
        self.processes = []
        for i in range(self.num_processes):
            process = TASProcess(i, self.lock, self)
            self.processes.append(process)
            process.start()
        
        self.log(f"Started {self.num_processes} processes with Test-and-Set")
    
    def stop(self):
        self.running = False
        for process in self.processes:
            process.stop()
        time.sleep(0.5)
    
    def pause(self):
        self.paused = True
    
    def resume(self):
        self.paused = False
    
    def reset(self):
        self.stop()
        self.processes = []
        self.lock = None
        self.running = False
        self.paused = False
    
    def get_statistics(self) -> dict:
        stats = super().get_statistics()
        stats.update({
            'num_processes': self.num_processes,
            'critical_section_counts': [p.critical_section_count for p in self.processes],
            'total_entries': sum(p.critical_section_count for p in self.processes)
        })
        return stats
