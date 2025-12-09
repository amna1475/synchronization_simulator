"""
Readers-Writers Problem Implementation
Multiple readers can read simultaneously, but writers need exclusive access
"""
import threading
import time
import random
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base_algorithm import BaseAlgorithm

class Reader(threading.Thread):
    """Reader thread"""
    
    def __init__(self, reader_id: int, algorithm: 'ReadersWriters'):
        super().__init__()
        self.reader_id = reader_id
        self.algorithm = algorithm
        self.running = True
        self.read_count = 0
        self.daemon = True
        
    def run(self):
        """Main reader loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                self.think()
                self.start_read()
                self.read()
                self.finish_read()
            else:
                time.sleep(0.1)
    
    def think(self):
        """Reader thinks (not reading)"""
        self.algorithm.update_state(self.reader_id, "THINKING", {
            'count': self.read_count,
            'type': 'reader'
        })
        time.sleep(random.uniform(0.5, 2.0))
    
    def start_read(self):
        """Enter reading section"""
        # Acquire reader mutex
        self.algorithm.reader_mutex.acquire()
        self.algorithm.reader_count += 1
        
        # First reader locks resource
        if self.algorithm.reader_count == 1:
            self.algorithm.resource_mutex.acquire()
            self.algorithm.log(f"Reader {self.reader_id} locked resource (first reader)")
        
        self.algorithm.reader_mutex.release()
        
        self.algorithm.log(f"Reader {self.reader_id} started reading (Active readers: {self.algorithm.reader_count})")
    
    def read(self):
        """Read the shared resource"""
        self.algorithm.update_state(self.reader_id, "READING", {
            'count': self.read_count,
            'type': 'reader'
        })
        self.read_count += 1
        time.sleep(random.uniform(0.5, 1.5))
    
    def finish_read(self):
        """Exit reading section"""
        self.algorithm.reader_mutex.acquire()
        self.algorithm.reader_count -= 1
        
        # Last reader unlocks resource
        if self.algorithm.reader_count == 0:
            self.algorithm.resource_mutex.release()
            self.algorithm.log(f"Reader {self.reader_id} unlocked resource (last reader)")
        
        self.algorithm.reader_mutex.release()
        
        self.algorithm.log(f"Reader {self.reader_id} finished reading (Active readers: {self.algorithm.reader_count})")
    
    def stop(self):
        self.running = False

class Writer(threading.Thread):
    """Writer thread"""
    
    def __init__(self, writer_id: int, algorithm: 'ReadersWriters'):
        super().__init__()
        self.writer_id = writer_id
        self.algorithm = algorithm
        self.running = True
        self.write_count = 0
        self.daemon = True
        
    def run(self):
        """Main writer loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                self.think()
                self.start_write()
                self.write()
                self.finish_write()
            else:
                time.sleep(0.1)
    
    def think(self):
        """Writer thinks (not writing)"""
        self.algorithm.update_state(self.writer_id + 1000, "THINKING", {
            'count': self.write_count,
            'type': 'writer'
        })
        time.sleep(random.uniform(1.0, 3.0))
    
    def start_write(self):
        """Enter writing section"""
        self.algorithm.update_state(self.writer_id + 1000, "WAITING", {
            'count': self.write_count,
            'type': 'writer'
        })
        self.algorithm.log(f"Writer {self.writer_id} requesting write access")
        
        # Acquire exclusive access
        self.algorithm.resource_mutex.acquire()
        self.algorithm.log(f"Writer {self.writer_id} acquired write access")
    
    def write(self):
        """Write to the shared resource"""
        self.algorithm.update_state(self.writer_id + 1000, "WRITING", {
            'count': self.write_count,
            'type': 'writer'
        })
        self.algorithm.log(f"Writer {self.writer_id} is writing")
        
        self.write_count += 1
        time.sleep(random.uniform(0.5, 1.5))
    
    def finish_write(self):
        """Exit writing section"""
        self.algorithm.resource_mutex.release()
        self.algorithm.log(f"Writer {self.writer_id} released write access")
    
    def stop(self):
        self.running = False

class ReadersWriters(BaseAlgorithm):
    """Readers-Writers Problem Simulator"""
    
    def __init__(self):
        super().__init__("Readers-Writers")
        self.num_readers = 3
        self.num_writers = 2
        self.readers: List[Reader] = []
        self.writers: List[Writer] = []
        
        # Synchronization primitives
        self.resource_mutex = None
        self.reader_mutex = None
        self.reader_count = 0
        
    def initialize(self, num_readers: int = 3, num_writers: int = 2):
        """Initialize the readers-writers problem"""
        self.num_readers = num_readers
        self.num_writers = num_writers
        self.reset()
        
    def start(self):
        """Start the simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        # Initialize synchronization
        self.resource_mutex = threading.Lock()
        self.reader_mutex = threading.Lock()
        self.reader_count = 0
        
        # Create readers
        self.readers = []
        for i in range(self.num_readers):
            reader = Reader(i, self)
            self.readers.append(reader)
            reader.start()
        
        # Create writers
        self.writers = []
        for i in range(self.num_writers):
            writer = Writer(i, self)
            self.writers.append(writer)
            writer.start()
        
        self.log(f"Started {self.num_readers} readers and {self.num_writers} writers")
    
    def stop(self):
        """Stop the simulation"""
        self.running = False
        
        for reader in self.readers:
            reader.stop()
        for writer in self.writers:
            writer.stop()
        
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
        self.readers = []
        self.writers = []
        self.resource_mutex = None
        self.reader_mutex = None
        self.reader_count = 0
        self.running = False
        self.paused = False
    
    def get_statistics(self) -> dict:
        """Get current statistics"""
        stats = super().get_statistics()
        stats.update({
            'num_readers': self.num_readers,
            'num_writers': self.num_writers,
            'active_readers': self.reader_count,
            'read_counts': [r.read_count for r in self.readers],
            'write_counts': [w.write_count for w in self.writers],
            'total_reads': sum(r.read_count for r in self.readers),
            'total_writes': sum(w.write_count for w in self.writers)
        })
        return stats