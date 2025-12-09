# gui/__init__.py

from .main_window import MainWindow
from .dining_philosophers_view import DiningPhilosophersView
from .producer_consumer_view import ProducerConsumerView
from .readers_writers_view import ReadersWritersView
from .comparison_view import ComparisonView
from .styles import Styles

__all__ = [
    "MainWindow",
    "DiningPhilosophersView",
    "ProducerConsumerView",
    "ReadersWritersView",
    "ComparisonView",
    "Styles"
]
