"""
Composite grade strategy for persisting to multiple backends.
"""

from typing import List
from .base import GradeStrategy
from ..models import GradeRequest, GradeResult
from ..utils.errors import GradeError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CompositeGradeStrategy(GradeStrategy):
    """
    Grade strategy that persists to multiple backends.
    
    Executes all provided strategies and aggregates results.
    """
    
    def __init__(self, strategies: List[GradeStrategy]):
        """
        Initialize composite grade strategy.
        
        Args:
            strategies: List of grade strategies to execute
        """
        if not strategies:
            raise ValueError("At least one grade strategy must be provided")
        
        self.strategies = strategies
        self.logger = get_logger(__name__)
    
    def grade(self, request: GradeRequest) -> GradeResult:
        """
        Calculate and persist grade to all configured backends.
        
        Args:
            request: GradeRequest with evaluation result, coursework, and submission
        
        Returns:
            GradeResult with final grade and all persistence information
        """
        # Calculate final grade once (using first strategy's method)
        max_points = request.coursework.max_points or 100.0
        final_grade = self.calculate_final_grade(
            total_grade=request.evaluation_result.total_grade,
            max_points=max_points
        )
        
        # Execute all strategies
        persisted_to = []
        errors = []
        
        for strategy in self.strategies:
            try:
                result = strategy.grade(request)
                if result.success:
                    persisted_to.extend(result.persisted_to)
                else:
                    errors.append(f"{type(strategy).__name__}: {result.error}")
            except Exception as e:
                error_msg = f"{type(strategy).__name__}: {str(e)}"
                errors.append(error_msg)
                self.logger.warning(f"Error in grade strategy {type(strategy).__name__}: {e}")
        
        # Determine overall success
        success = len(persisted_to) > 0
        error = "; ".join(errors) if errors else None
        
        if not success and error:
            self.logger.error(f"All grade strategies failed: {error}")
        
        return GradeResult(
            final_grade=final_grade,
            persisted_to=persisted_to,
            success=success,
            error=error
        )


