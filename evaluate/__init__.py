"""
Evaluate strategies for processing files and evaluating with AI.
"""

from .base import EvaluateStrategy
from .gemini import GeminiEvaluateStrategy

__all__ = [
    'EvaluateStrategy',
    'GeminiEvaluateStrategy',
]


