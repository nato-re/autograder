"""
Base interface for grade strategies.
"""

from abc import ABC, abstractmethod
from ..models import GradeRequest, GradeResult, FinalGrade
from ..utils.errors import GradeError


class GradeStrategy(ABC):
    """
    Abstract base class for grade strategies.
    
    Grade strategies handle calculating final grades, scaling to max points,
    and persisting to various storage backends.
    """
    
    @abstractmethod
    def grade(self, request: GradeRequest) -> GradeResult:
        """
        Calculate and persist a grade.
        
        Args:
            request: GradeRequest with evaluation result, coursework, and submission
        
        Returns:
            GradeResult with final grade and persistence information
        
        Raises:
            GradeError if grading fails
        """
        pass
    
    def calculate_final_grade(
        self,
        total_grade: float,
        max_points: float
    ) -> FinalGrade:
        """
        Calculate final grade with scaling.
        
        Args:
            total_grade: Raw grade from evaluation
            max_points: Maximum points for the coursework
        
        Returns:
            FinalGrade with raw, scaled, and percentage
        """
        scaled_grade = min(total_grade, max_points) if max_points > 0 else total_grade
        percentage = (scaled_grade / max_points * 100) if max_points > 0 else 0.0
        
        return FinalGrade(
            raw_grade=total_grade,
            scaled_grade=scaled_grade,
            max_points=max_points,
            percentage=percentage
        )


