"""
OpenAI evaluate strategy implementation (placeholder).
"""

from .base import EvaluateStrategy
from ..models import EvaluationRequest, EvaluationResult
from ..utils.errors import EvaluateError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class OpenAIEvaluateStrategy(EvaluateStrategy):
    """
    Evaluate strategy using OpenAI API.
    
    TODO: Implement OpenAI API integration.
    """
    
    def evaluate(self, request: EvaluationRequest) -> EvaluationResult:
        """
        Evaluate a submission using OpenAI API.
        
        Args:
            request: EvaluationRequest with extracted submission and requirements
        
        Returns:
            EvaluationResult with requirement grades and summary
        
        Raises:
            EvaluateError if evaluation fails
        """
        raise NotImplementedError("OpenAI evaluate strategy not yet implemented")


