"""
Base interface for evaluate strategies.
"""

from abc import ABC, abstractmethod
from ..models import EvaluationRequest, EvaluationResult
from ..utils.errors import EvaluateError


class EvaluateStrategy(ABC):
    """
    Abstract base class for evaluate strategies.
    
    Evaluate strategies handle processing files, extracting requirements,
    building prompts, and sending to LLM APIs for evaluation.
    """
    
    @abstractmethod
    def evaluate(self, request: EvaluationRequest) -> EvaluationResult:
        """
        Evaluate a submission using AI.
        
        Args:
            request: EvaluationRequest with extracted submission and requirements
        
        Returns:
            EvaluationResult with requirement grades and summary
        
        Raises:
            EvaluateError if evaluation fails
        """
        pass


