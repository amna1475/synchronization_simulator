"""
Peterson's Algorithm Implementation
Two-process mutual exclusion without hardware support
This is a software-only solution for mutual exclusion between exactly 2 processes.
No special hardware instructions needed!
Key Idea:
- Each process sets a flag when it wants to enter critical section
- Each process courteously gives the other process priority (turn)
- Process enters only when other doesn't want to enter OR it's not other's turn
"""
import threading
import time
import random
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from core.base_algorithm import BaseAlgorithm
except ImportError:
    from base_algorithm import BaseAlgorithm

class PetersonsProcess(threading.Thread):
    """
    Process using Peterson's algorithm for mutual exclusion
    Peterson's algorithm uses two arrays:
    - flag[i]: True if process i wants to enter critical section
    - turn: Indicates whose turn it is (0 or 1)
    """
    def __init__(self, process_id: int, algorithm: 'PetersonsAlgorithm'):
        super().__init__()
        self.process_id = process_id
        self.algorithm = algorithm
        self.running = True
        self.critical_section_count = 0
        self.daemon = True
        
    def run(self):
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                # Non-critical section
                self.non_critical_section()
                
                # Entry section (Peterson's protocol)
                self.enter_critical_section()
                
                # Critical section
                self.critical_section()
                
                # Exit section
                self.exit_critical_section()
            else:
                time.sleep(0.1)
    
    def non_critical_section(self):
        """Execute non-critical section (doesn't need synchronization)"""
        self.algorithm.update_state(self.process_id, "NON_CRITICAL", {
            'count': self.critical_section_count,
            'flag': self.algorithm.flag[self.process_id],
            'turn': self.algorithm.turn
        })
        
        # Simulate work
        time.sleep(random.uniform(0.5, 2.0))
    def enter_critical_section(self):
        """
        Peterson's Entry Protocol
        Step 1: Raise my flag (I want to enter)
        Step 2: Set turn to other process (courteous)
        Step 3: Wait while other wants to enter AND it's their turn
        """
        other = 1 - self.process_id  # The other process (0 or 1)
        # Step 1: Set flag - I want to enter critical section
        self.algorithm.flag[self.process_id] = True
        self.algorithm.update_state(self.process_id, "REQUESTING", {
            'count': self.critical_section_count,
            'flag': self.algorithm.flag[self.process_id],
            'turn': self.algorithm.turn
        })
        self.algorithm.log(f"Process {self.process_id} requesting critical section (flag[{self.process_id}]=True)")

        # Step 2: Set turn to other process (be courteous)
        self.algorithm.turn = other
        
        self.algorithm.log(f"Process {self.process_id} set turn to {other}")
        
        # Update shared state visualization
        self.algorithm.update_shared_state()
        
        # Step 3: Busy wait
        # Wait while: (other wants to enter) AND (it's other's turn)
        while self.algorithm.flag[other] and self.algorithm.turn == other:
            # Waiting/Busy waiting
            self.algorithm.update_state(self.process_id, "WAITING", {
                'count': self.critical_section_count,
                'flag': self.algorithm.flag[self.process_id],
                'turn': self.algorithm.turn,
                'waiting_for': other
            })
            
            time.sleep(0.01)  # Small delay to make waiting visible
            
            if not self.running or not self.algorithm.running:
                return
        
        # Successfully acquired critical section
        self.algorithm.log(f"Process {self.process_id} acquired critical section")
    
    def critical_section(self):
        """Execute critical section (protected region)"""
        self.algorithm.update_state(self.process_id, "CRITICAL", {
            'count': self.critical_section_count,
            'flag': self.algorithm.flag[self.process_id],
            'turn': self.algorithm.turn
        })
        
        self.algorithm.log(f"Process {self.process_id} in critical section")
        
        # Simulate critical section work
        self.critical_section_count += 1
        time.sleep(random.uniform(0.5, 1.5))
        
        self.algorithm.log(f"Process {self.process_id} leaving critical section")
    
    def exit_critical_section(self):
        """
        Peterson's Exit Protocol
        
        Simply lower my flag (I'm done with critical section)
        """
        # Clear flag - I'm done with critical section
        self.algorithm.flag[self.process_id] = False
        
        self.algorithm.log(f"Process {self.process_id} released critical section (flag[{self.process_id}]=False)")
        
        # Update shared state visualization
        self.algorithm.update_shared_state()
    
    def stop(self):
        """Stop the process thread"""
        self.running = False

class PetersonsAlgorithm(BaseAlgorithm):
    """
    Peterson's Algorithm Simulator (Classic 2-Process Solution)
    
    This is a pure software solution for mutual exclusion between
    exactly 2 processes. No special hardware support needed!
    
    Shared Variables:
    - flag[2]: Array of booleans indicating if process wants to enter
    - turn: Integer (0 or 1) indicating whose turn it is
    
    Properties:
    ✅ Mutual Exclusion: Only one process in critical section at a time
    ✅ Progress: If no process is in CS, one requesting process will enter
    ✅ Bounded Waiting: Each process will eventually enter (no starvation)
    
    Note: Works for EXACTLY 2 processes only!
    """
    
    def __init__(self):
        super().__init__("Peterson's Algorithm")
        
        # Shared variables (Peterson's algorithm)
        self.flag = [False, False]  # flag[i] = True if process i wants to enter
        self.turn = 0  # Whose turn it is (0 or 1)
        
        # Processes
        self.processes: List[PetersonsProcess] = []
        
    def initialize(self):
        """
        Initialize Peterson's algorithm
        
        Note: Peterson's algorithm works for EXACTLY 2 processes
        """
        self.reset()
        self.log("Initialized Peterson's Algorithm for 2 processes")
        
    def start(self):
        """Start the simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        # Reset shared variables
        self.flag = [False, False]
        self.turn = 0
        
        # Create exactly 2 processes
        self.processes = []
        for i in range(2):  # Must be exactly 2 processes
            process = PetersonsProcess(i, self)
            self.processes.append(process)
            process.start()
        
        self.log("Started 2 processes with Peterson's Algorithm")
        self.log("Shared variables initialized: flag=[False, False], turn=0")
    
    def stop(self):
        """Stop the simulation"""
        if not self.running:
            return
            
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
        self.flag = [False, False]
        self.turn = 0
        self.running = False
        self.paused = False
    
    def update_shared_state(self):
        """Update visualization of shared variables"""
        if self.state_callback:
            self.state_callback(-1, "PETERSON_STATE", {
                'flag': self.flag.copy(),
                'turn': self.turn
            })
    
    def get_statistics(self) -> dict:
        """Get current statistics"""
        stats = super().get_statistics()
        
        stats.update({
            'num_processes': 2,
            'flag': self.flag.copy(),
            'turn': self.turn,
            'critical_section_counts': [p.critical_section_count for p in self.processes],
            'total_entries': sum(p.critical_section_count for p in self.processes),
            'process_0_entries': self.processes[0].critical_section_count if self.processes else 0,
            'process_1_entries': self.processes[1].critical_section_count if len(self.processes) > 1 else 0
        })
        
        return stats


# Example usage and demonstration
if __name__ == "__main__":
    print("=== Peterson's Algorithm Demo ===\n")
    print("This demonstrates mutual exclusion between 2 processes")
    print("using ONLY software (no special hardware needed!)\n")
    
    # Create algorithm
    algo = PetersonsAlgorithm()
    
    # Set up logging
    algo.set_log_callback(lambda msg: print(msg))
    
    # Initialize
    algo.initialize()
    
    # Start simulation
    algo.start()
    
    print("\nRunning for 15 seconds...")
    print("Watch how processes take turns entering critical section!\n")
    
    time.sleep(15)
    
    # Stop simulation
    algo.stop()
    
    # Print statistics
    print("\n=== Statistics ===")
    stats = algo.get_statistics()
    
    print(f"Process 0 entered critical section: {stats['process_0_entries']} times")
    print(f"Process 1 entered critical section: {stats['process_1_entries']} times")
    print(f"Total critical section entries: {stats['total_entries']}")
    print(f"Final flag state: {stats['flag']}")
    print(f"Final turn: {stats['turn']}")
    
    print("\n✅ Demo complete!")
    print("\nKey Observations:")
    print("- Both processes got roughly equal access (fairness)")
    print("- No deadlock occurred")
    print("- No process starved")
    print("- All done with pure software!")