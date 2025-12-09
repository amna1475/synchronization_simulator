import threading
import time
import random
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base_algorithm import BaseAlgorithm

class CompareAndSwapLock:
    """Simulates hardware Compare-and-Swap instruction"""
    
    def __init__(self):
        self.lock_var = 0  # 0 = unlocked, 1 = locked
        self.hardware_lock = threading.Lock()
    
    def compare_and_swap(self, expected, new_value):
        """Atomic Compare-and-Swap operation"""
        with self.hardware_lock:
            old_value = self.lock_var
            if old_value == expected:
                self.lock_var = new_value
            return old_value

class CASProcess(threading.Thread):
    """Process using Compare-and-Swap"""
    
    def __init__(self, process_id: int, lock: CompareAndSwapLock, algorithm: 'CompareAndSwapAlgorithm'):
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
        self.algorithm.update_state(self.process_id, "NON_CRITICAL", {
            'count': self.critical_section_count
        })
        time.sleep(random.uniform(0.5, 2.0))
    
    def enter_critical_section(self):
        """Acquire lock using Compare-and-Swap"""
        self.algorithm.update_state(self.process_id, "REQUESTING", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} requesting critical section")
        
        # Busy wait using Compare-and-Swap
        while self.lock.compare_and_swap(0, 1) != 0:
            self.algorithm.update_state(self.process_id, "WAITING", {
                'count': self.critical_section_count
            })
            time.sleep(0.01)
        
        self.algorithm.log(f"Process {self.process_id} acquired lock via CAS")
    
    def critical_section(self):
        self.algorithm.update_state(self.process_id, "CRITICAL", {
            'count': self.critical_section_count
        })
        self.algorithm.log(f"Process {self.process_id} in critical section")
        
        self.critical_section_count += 1
        time.sleep(random.uniform(0.5, 1.5))
    
    def exit_critical_section(self):
        """Release lock"""
        self.lock.lock_var = 0
        self.algorithm.log(f"Process {self.process_id} released lock")
    
    def stop(self):
        self.running = False

class CompareAndSwapAlgorithm(BaseAlgorithm):
    """Compare-and-Swap Algorithm Simulator"""
    
    def __init__(self):
        super().__init__("Compare-and-Swap")
        self.num_processes = 3
        self.processes: List[CASProcess] = []
        self.lock = None
        
    def initialize(self, num_processes: int = 3):
        self.num_processes = num_processes
        self.reset()
        
    def start(self):
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        self.lock = CompareAndSwapLock()
        
        self.processes = []
        for i in range(self.num_processes):
            process = CASProcess(i, self.lock, self)
            self.processes.append(process)
            process.start()
        
        self.log(f"Started {self.num_processes} processes with Compare-and-Swap")
    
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
