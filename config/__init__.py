"""
Configuration system for the autograder.
"""

from .base import GradingConfig
from .loader import ConfigLoader

__all__ = [
    'GradingConfig',
    'ConfigLoader',
]


