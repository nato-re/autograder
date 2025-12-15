"""
Google Classroom grade strategy implementation.
"""

from .base import GradeStrategy
from ..models import GradeRequest, GradeResult
from ..utils.errors import GradeError
from ..utils.logger import get_logger
from ..integrations.google import ClassroomService

logger = get_logger(__name__)


class ClassroomGradeStrategy(GradeStrategy):
    """
    Grade strategy that posts grades to Google Classroom.
    
    Wraps the existing ClassroomService update_grade functionality.
    """
    
    def __init__(self):
        """Initialize Classroom grade strategy."""
        self.service = ClassroomService()
        self.logger = get_logger(__name__)
    
    def grade(self, request: GradeRequest) -> GradeResult:
        """
        Calculate and post grade to Google Classroom.
        
        Args:
            request: GradeRequest with evaluation result, coursework, and submission
        
        Returns:
            GradeResult with final grade and persistence information
        """
        try:
            evaluation_result = request.evaluation_result
            coursework = request.coursework
            submission = request.submission
            
            # Calculate final grade
            max_points = coursework.max_points or 100.0
            final_grade = self.calculate_final_grade(
                total_grade=evaluation_result.total_grade,
                max_points=max_points
            )
            
            # Build grade explanation for comment
            explanations = []
            for req_grade in evaluation_result.requirement_grades:
                explanations.append(
                    f"{req_grade.requirement}: {req_grade.explanation} (Grade: {req_grade.grade})"
                )
            if evaluation_result.summary:
                explanations.append(f"\nSummary: {evaluation_result.summary}")
            grade_explanation = "\n".join(explanations)
            
            # Post grade to Classroom using existing service
            # Note: update_grade expects specific format, we adapt our data
            grade_data = {
                'score': final_grade.percentage,
                'scaled_score': final_grade.scaled_grade,
                'passed_tests': len([rg for rg in evaluation_result.requirement_grades if rg.grade > 0]),
                'total_tests': len(evaluation_result.requirement_grades)
            }
            
            result = self.service.update_grade(
                course_id=submission.course_id,
                coursework_id=submission.coursework_id,
                submission_id=submission.id,
                grade_data=grade_data,
                scaled_score=final_grade.scaled_grade
            )
            
            self.logger.info(
                f"Successfully posted grade to Classroom: {final_grade.scaled_grade}/{final_grade.max_points}"
            )
            
            return GradeResult(
                final_grade=final_grade,
                persisted_to=['classroom'],
                success=True
            )
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error posting grade to Classroom: {error_msg}")
            return GradeResult(
                final_grade=self.calculate_final_grade(0.0, request.coursework.max_points or 100.0),
                persisted_to=[],
                success=False,
                error=error_msg
            )


