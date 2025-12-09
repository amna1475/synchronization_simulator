# problems/__init__.py

from .dining_philosophers import DiningPhilosophers
from .producer_consumer import ProducerConsumer
from .readers_writers import ReadersWriters

__all__ = [
    "DiningPhilosophers",
    "ProducerConsumer",
    "ReadersWriters"
]
