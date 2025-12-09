"""
Producer-Consumer Problem with Bounded Buffer
"""
import threading
import time
import random
from queue import Queue
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base_algorithm import BaseAlgorithm
class Producer(threading.Thread):
    """Producer thread that adds items to buffer"""
    def __init__(self, producer_id: int, algorithm: 'ProducerConsumer'):
        super().__init__()
        self.producer_id = producer_id
        self.algorithm = algorithm
        self.running = True
        self.items_produced = 0
        self.daemon = True
        
    def run(self):
        """Main producer loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                self.produce()
                time.sleep(random.uniform(0.5, 2.0))
            else:
                time.sleep(0.1)
    
    def produce(self):
        """Produce an item and add to buffer"""
        # Wait if buffer is full
        self.algorithm.empty_semaphore.acquire()
        self.algorithm.mutex.acquire()
        
        item = f"Item-{self.producer_id}-{self.items_produced}"
        self.algorithm.buffer.append(item)
        self.items_produced += 1
        
        self.algorithm.log(f"Producer {self.producer_id} produced {item} (Buffer: {len(self.algorithm.buffer)}/{self.algorithm.buffer_size})")
        self.algorithm.update_buffer_state()
        self.algorithm.update_state(self.producer_id, "PRODUCING", {
            'items_produced': self.items_produced,
            'type': 'producer'
        })
        
        self.algorithm.mutex.release()
        self.algorithm.full_semaphore.release()
    
    def stop(self):
        """Stop the producer"""
        self.running = False

class Consumer(threading.Thread):
    """Consumer thread that removes items from buffer"""
    def __init__(self, consumer_id: int, algorithm: 'ProducerConsumer'):
        super().__init__()
        self.consumer_id = consumer_id
        self.algorithm = algorithm
        self.running = True
        self.items_consumed = 0
        self.daemon = True
        
    def run(self):
        """Main consumer loop"""
        while self.running and self.algorithm.running:
            if not self.algorithm.paused:
                self.consume()
                time.sleep(random.uniform(0.5, 2.0))
            else:
                time.sleep(0.1)
    
    def consume(self):
        """Consume an item from buffer"""
        # Wait if buffer is empty
        self.algorithm.full_semaphore.acquire()
        self.algorithm.mutex.acquire()
        
        if self.algorithm.buffer:
            item = self.algorithm.buffer.pop(0)
            self.items_consumed += 1
            
            self.algorithm.log(f"Consumer {self.consumer_id} consumed {item} (Buffer: {len(self.algorithm.buffer)}/{self.algorithm.buffer_size})")
            self.algorithm.update_buffer_state()
            self.algorithm.update_state(self.consumer_id + 1000, "CONSUMING", {
                'items_consumed': self.items_consumed,
                'type': 'consumer'
            })
        
        self.algorithm.mutex.release()
        self.algorithm.empty_semaphore.release()
    
    def stop(self):
        """Stop the consumer"""
        self.running = False

class ProducerConsumer(BaseAlgorithm):
    """Producer-Consumer Problem Simulator"""
    
    def __init__(self):
        super().__init__("Producer-Consumer")
        self.num_producers = 2
        self.num_consumers = 2
        self.buffer_size = 5
        self.producers: List[Producer] = []
        self.consumers: List[Consumer] = []
        self.buffer: List[str] = []
        self.mutex = None
        self.empty_semaphore = None
        self.full_semaphore = None
        
    def initialize(self, num_producers: int = 2, num_consumers: int = 2, buffer_size: int = 5):
        """Initialize the producer-consumer problem"""
        self.num_producers = num_producers
        self.num_consumers = num_consumers
        self.buffer_size = buffer_size
        self.reset()
        
    def start(self):
        """Start the simulation"""
        if self.running:
            return
        
        self.running = True
        self.paused = False
        self.start_time = time.time()
        
        # Initialize synchronization primitives
        self.buffer = []
        self.mutex = threading.Semaphore(1)
        self.empty_semaphore = threading.Semaphore(self.buffer_size)
        self.full_semaphore = threading.Semaphore(0)
        
        # Create and start producers
        self.producers = []
        for i in range(self.num_producers):
            producer = Producer(i, self)
            self.producers.append(producer)
            producer.start()
        
        # Create and start consumers
        self.consumers = []
        for i in range(self.num_consumers):
            consumer = Consumer(i, self)
            self.consumers.append(consumer)
            consumer.start()
        
        self.log(f"Started {self.num_producers} producers and {self.num_consumers} consumers (Buffer size: {self.buffer_size})")
    
    def stop(self):
        """Stop the simulation"""
        self.running = False
        
        for producer in self.producers:
            producer.stop()
        for consumer in self.consumers:
            consumer.stop()
        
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
        self.producers = []
        self.consumers = []
        self.buffer = []
        self.running = False
        self.paused = False
    
    def update_buffer_state(self):
        """Update buffer state for visualization"""
        if self.state_callback:
            self.state_callback(-1, "BUFFER_UPDATE", {
                'buffer': self.buffer.copy(),
                'size': len(self.buffer),
                'capacity': self.buffer_size
            })
    
    def get_statistics(self) -> dict:
        """Get current statistics"""
        stats = super().get_statistics()
        stats.update({
            'num_producers': self.num_producers,
            'num_consumers': self.num_consumers,
            'buffer_size': self.buffer_size,
            'current_buffer': len(self.buffer),
            'total_produced': sum(p.items_produced for p in self.producers),
            'total_consumed': sum(c.items_consumed for c in self.consumers)
        })
        return stats