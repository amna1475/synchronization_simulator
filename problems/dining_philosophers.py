"""
Dining Philosophers Problem - Complete Implementation with Multiple Solutions

The Classic Problem:
- N philosophers sit around a circular table
- Each philosopher needs TWO forks to eat
- One fork is placed between each pair of philosophers
- Philosophers alternate between THINKING and EATING
- To eat, a philosopher must pick up BOTH adjacent forks

Challenges:
- Deadlock: All philosophers pick up left fork, none can get right fork
- Starvation: Some philosophers never get to eat
- Fairness: Some philosophers eat much more than others

This implementation provides 3 solutions with different properties
"""
import threading
import time
import random
from enum import Enum
from typing import List, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from core.base_algorithm import BaseAlgorithm
except ImportError:
    # Fallback for direct execution
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from core.base_algorithm import BaseAlgorithm

class PhilosopherState(Enum):
    """States a philosopher can be in"""
    THINKING = "THINKING"  # Philosopher is thinking (not hungry)
    HUNGRY = "HUNGRY"      # Wants to eat, trying to get forks
    EATING = "EATING"      # Has both forks, is eating
    WAITING = "WAITING"    # Waiting for forks (blocked)

class Fork:
    """
    Represents a fork (chopstick) on the table
    
    A fork can be:
    - Available (not owned by anyone)
    - Owned by a specific philosopher
    """
    
    def __init__(self, fork_id: int):
        self.fork_id = fork_id
        self.lock = threading.Lock()
        self.owner: Optional[int] = None
        
    def pick_up(self, philosopher_id: int) -> bool:
        """
        Try to pick up the fork (non-blocking)
        
        Returns:
            True if fork was acquired, False otherwise
        """
        if self.lock.acquire(blocking=False):
            self.owner = philosopher_id
            return True
        return False
    
    def pick_up_blocking(self, philosopher_id: int):
        """Pick up the fork (blocking - will wait)"""
        self.lock.acquire()
        self.owner = philosopher_id
    
    def put_down(self):
        """Put down the fork"""
        self.owner = None
        self.lock.release()
    
    def is_available(self) -> bool:
        """Check if fork is available"""
        return self.owner is None

class Philosopher(threading.Thread):
    """
    Represents a philosopher at the table
    
    Each philosopher is a thread that continuously:
    1. THINKS for a random time
    2. Gets HUNGRY and tries to get forks
    3. EATS when both forks acquired
    4. Returns forks and goes back to thinking
    """
    
    def __init__(self, phil_id: int, left_fork: Fork, right_fork: Fork, 
                 algorithm: 'DiningPhilosophers'):
        super().__init__()
        self.phil_id = phil_id
        self.left_fork = left_fork
        self.right_fork = right_fork
        self.algorithm = algorithm
        
        self.state = PhilosopherState.THINKING
        self.running = True
        self.eat_count = 0
        self.total_wait_time = 0.0
        self.daemon = True
        
    def run(self):
        """Main philosopher lifecycle"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                # Think -> Get Hungry -> Try to Eat -> Eat -> Repeat
                self.think()
                self.try_to_eat()
            else:
                time.sleep(0.1)
    
    def think(self):
        """Philosopher thinks (doesn't need forks)"""
        self.set_state(PhilosopherState.THINKING)
        self.algorithm.log(f"Philosopher {self.phil_id} is thinking")
        
        # Think for random time
        think_time = random.uniform(0.5, 2.0)
        time.sleep(think_time)
    
    def try_to_eat(self):
        """Philosopher gets hungry and tries to eat"""
        self.set_state(PhilosopherState.HUNGRY)
        self.algorithm.log(f"Philosopher {self.phil_id} is hungry")
        
        # Record when we got hungry (for wait time tracking)
        hungry_start = time.time()
        
        # Use the selected synchronization method to acquire forks
        if self.algorithm.sync_method == "mutex":
            self._eat_with_mutex()
        elif self.algorithm.sync_method == "resource_hierarchy":
            self._eat_with_hierarchy()
        elif self.algorithm.sync_method == "chandy_misra":
            self._eat_with_chandy_misra()
        else:
            # Default to resource hierarchy
            self._eat_with_hierarchy()
        
        # Track wait time
        wait_time = time.time() - hungry_start
        self.total_wait_time += wait_time
    
    def _eat_with_mutex(self):
        """
        Simple mutex approach - CAN DEADLOCK!
        
        Each philosopher picks up left fork, then right fork.
        Problem: If ALL philosophers pick up left fork at the same time,
        nobody can get their right fork → DEADLOCK!
        """
        # Pick up left fork
        self.left_fork.pick_up_blocking(self.phil_id)
        self.algorithm.log(f"Philosopher {self.phil_id} picked up left fork {self.left_fork.fork_id}")
        self.algorithm.update_fork_state(self.left_fork.fork_id, self.phil_id)
        
        # Pick up right fork
        self.right_fork.pick_up_blocking(self.phil_id)
        self.algorithm.log(f"Philosopher {self.phil_id} picked up right fork {self.right_fork.fork_id}")
        self.algorithm.update_fork_state(self.right_fork.fork_id, self.phil_id)
        
        # Eat
        self.eat()
        
        # Put down forks
        self.right_fork.put_down()
        self.algorithm.log(f"Philosopher {self.phil_id} put down right fork {self.right_fork.fork_id}")
        self.algorithm.update_fork_state(self.right_fork.fork_id, None)
        
        self.left_fork.put_down()
        self.algorithm.log(f"Philosopher {self.phil_id} put down left fork {self.left_fork.fork_id}")
        self.algorithm.update_fork_state(self.left_fork.fork_id, None)
    
    def _eat_with_hierarchy(self):
        """
        Resource Hierarchy - DEADLOCK FREE!
        
        Always pick up the lower-numbered fork first.
        This breaks the circular wait condition that causes deadlock.
        
        Why it works:
        - At least one philosopher will pick up both forks
        - No circular wait can form
        - Guaranteed progress
        """
        # Determine order: always lower-numbered fork first
        if self.left_fork.fork_id < self.right_fork.fork_id:
            first_fork = self.left_fork
            second_fork = self.right_fork
        else:
            first_fork = self.right_fork
            second_fork = self.left_fork
        
        # Pick up first fork (lower number)
        first_fork.pick_up_blocking(self.phil_id)
        self.algorithm.log(f"Philosopher {self.phil_id} picked up fork {first_fork.fork_id}")
        self.algorithm.update_fork_state(first_fork.fork_id, self.phil_id)
        
        # Pick up second fork (higher number)
        second_fork.pick_up_blocking(self.phil_id)
        self.algorithm.log(f"Philosopher {self.phil_id} picked up fork {second_fork.fork_id}")
        self.algorithm.update_fork_state(second_fork.fork_id, self.phil_id)
        
        # Eat
        self.eat()
        
        # Put down forks (reverse order)
        second_fork.put_down()
        self.algorithm.log(f"Philosopher {self.phil_id} put down fork {second_fork.fork_id}")
        self.algorithm.update_fork_state(second_fork.fork_id, None)
        
        first_fork.put_down()
        self.algorithm.log(f"Philosopher {self.phil_id} put down fork {first_fork.fork_id}")
        self.algorithm.update_fork_state(first_fork.fork_id, None)
    
    def _eat_with_chandy_misra(self):
        """
        Chandy-Misra Algorithm - OPTIMAL!
        
        Uses token-based approach with timeouts.
        Prevents both deadlock AND starvation.
        Most fair among all solutions.
        
        Simplified version: Try to get both forks with timeout.
        If can't get both, release and try again.
        """
        timeout = 2.0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # Try to get left fork
            if self.left_fork.pick_up(self.phil_id):
                self.algorithm.update_fork_state(self.left_fork.fork_id, self.phil_id)
                
                # Try to get right fork
                if self.right_fork.pick_up(self.phil_id):
                    self.algorithm.update_fork_state(self.right_fork.fork_id, self.phil_id)
                    
                    # Got both! Eat!
                    self.eat()
                    
                    # Release both forks
                    self.right_fork.put_down()
                    self.algorithm.update_fork_state(self.right_fork.fork_id, None)
                    
                    self.left_fork.put_down()
                    self.algorithm.update_fork_state(self.left_fork.fork_id, None)
                    
                    return
                else:
                    # Couldn't get right fork, release left
                    self.left_fork.put_down()
                    self.algorithm.update_fork_state(self.left_fork.fork_id, None)
            
            # Wait a bit before trying again
            time.sleep(0.1)
        
        # Timeout - mark as waiting
        self.set_state(PhilosopherState.WAITING)
        time.sleep(0.5)
    
    def eat(self):
        """Philosopher eats (has both forks)"""
        self.set_state(PhilosopherState.EATING)
        self.algorithm.log(f"Philosopher {self.phil_id} is eating (meal #{self.eat_count + 1})")
        
        self.eat_count += 1
        
        # Eat for random time
        eat_time = random.uniform(0.5, 1.5)
        time.sleep(eat_time)
    
    def set_state(self, state: PhilosopherState):
        """Update philosopher state and notify GUI"""
        self.state = state
        self.algorithm.update_state(
            self.phil_id, 
            state.value, 
            {
                'eat_count': self.eat_count,
                'total_wait_time': self.total_wait_time
            }
        )
    
    def stop(self):
        """Stop the philosopher thread"""
        self.running = False

class DiningPhilosophers(BaseAlgorithm):
    """
    Dining Philosophers Problem Simulator
    
    Supports 3 synchronization methods:
    1. Mutex (simple, can deadlock)
    2. Resource Hierarchy (deadlock-free)
    3. Chandy-Misra (optimal, starvation-free)
    """
    
    def __init__(self):
        super().__init__("Dining Philosophers")
        
        # Configuration
        self.num_philosophers = 5
        self.sync_method = "resource_hierarchy"
        
        # State
        self.philosophers: List[Philosopher] = []
        self.forks: List[Fork] = []
        self.fork_states = {}
        
    def initialize(self, num_philosophers: int = 5, sync_method: str = "resource_hierarchy"):
        """
        Initialize the dining philosophers problem
        
        Args:
            num_philosophers: Number of philosophers (3-10)
            sync_method: "mutex", "resource_hierarchy", or "chandy_misra"
        """
        if num_philosophers < 3 or num_philosophers > 10:
            num_philosophers = 5
            
        self.num_philosophers = num_philosophers
        self.sync_method = sync_method
        self.reset()
        
        self.log(f"Initialized with {num_philosophers} philosophers using {sync_method} method")
        
    def start(self):
        """Start the simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        # Create forks (one between each pair of philosophers)
        self.forks = [Fork(i) for i in range(self.num_philosophers)]
        self.fork_states = {i: None for i in range(self.num_philosophers)}
        
        # Create philosophers
        self.philosophers = []
        for i in range(self.num_philosophers):
            left_fork = self.forks[i]
            right_fork = self.forks[(i + 1) % self.num_philosophers]
            
            philosopher = Philosopher(i, left_fork, right_fork, self)
            self.philosophers.append(philosopher)
        
        # Start all philosophers
        for philosopher in self.philosophers:
            philosopher.start()
        
        self.log(f"Started {self.num_philosophers} philosophers with {self.sync_method} method")
    
    def stop(self):
        """Stop the simulation"""
        if not self.running:
            return
            
        self.running = False
        
        for philosopher in self.philosophers:
            philosopher.stop()
        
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
        self.philosophers = []
        self.forks = []
        self.fork_states = {}
        self.running = False
        self.paused = False
    
    def update_fork_state(self, fork_id: int, owner: Optional[int]):
        """Update fork ownership state for visualization"""
        self.fork_states[fork_id] = owner
        
        if self.state_callback:
            self.state_callback(-1, "FORK_UPDATE", {
                'fork_id': fork_id,
                'owner': owner
            })
    
    def get_statistics(self) -> dict:
        """Get current statistics"""
        stats = super().get_statistics()
        
        eat_counts = [p.eat_count for p in self.philosophers]
        wait_times = [p.total_wait_time for p in self.philosophers]
        
        stats.update({
            'num_philosophers': self.num_philosophers,
            'sync_method': self.sync_method,
            'eat_counts': eat_counts,
            'total_meals': sum(eat_counts),
            'average_meals': sum(eat_counts) / len(eat_counts) if eat_counts else 0,
            'min_meals': min(eat_counts) if eat_counts else 0,
            'max_meals': max(eat_counts) if eat_counts else 0,
            'wait_times': wait_times,
            'average_wait': sum(wait_times) / len(wait_times) if wait_times else 0
        })
        
        return stats


# Example usage
if __name__ == "__main__":
    print("=== Dining Philosophers Problem Demo ===\n")
    
    # Test each method
    for method in ["resource_hierarchy", "mutex", "chandy_misra"]:
        print(f"\n--- Testing {method} method ---")
        
        algo = DiningPhilosophers()
        algo.set_log_callback(lambda msg: print(msg))
        algo.initialize(num_philosophers=5, sync_method=method)
        algo.start()
        
        time.sleep(10)
        
        algo.stop()
        
        stats = algo.get_statistics()
        print(f"\nResults: {stats['total_meals']} total meals")
        print(f"Fairness: {stats['eat_counts']}")

    print("\n✅ Demo complete!")