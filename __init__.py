"""
Refactored Autograder System

A flexible, extensible autograder that supports multiple LLMs, LMSs, and storage backends.
"""

from .core import GradingPipeline
from .config import GradingConfig, ConfigLoader
from .api import GradingRunner

__version__ = "0.1.0"

__all__ = [
    'GradingPipeline',
    'GradingConfig',
    'ConfigLoader',
    'GradingRunner',
]

