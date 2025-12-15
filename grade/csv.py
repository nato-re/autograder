"""
CSV grade strategy implementation.
"""

from typing import Optional
from .base import GradeStrategy
from ..models import GradeRequest, GradeResult
from ..utils.errors import GradeError
from ..utils.logger import get_logger
from ..integrations.csv_report import CSVReport

logger = get_logger(__name__)


class CSVGradeStrategy(GradeStrategy):
    """
    Grade strategy that persists grades to CSV files.
    
    Wraps the existing GradingReport functionality.
    """
    
    def __init__(self, report_path: str = 'reports/autograder_grading.csv'):
        """
        Initialize CSV grade strategy.
        
        Args:
            report_path: Path to CSV report file
        """
        self.report = CSVReport(report_path=report_path)
        self.report_path = report_path
        self.logger = get_logger(__name__)
    
    def grade(self, request: GradeRequest) -> GradeResult:
        """
        Calculate and persist grade to CSV.
        
        Args:
            request: GradeRequest with evaluation result, coursework, and submission
        
        Returns:
            GradeResult with final grade and persistence information
        """
        try:
            evaluation_result = request.evaluation_result
            coursework = request.coursework
            submission = request.submission
            student = request.student
            course = request.course
            
            # Calculate final grade
            max_points = coursework.max_points or 100.0
            final_grade = self.calculate_final_grade(
                total_grade=evaluation_result.total_grade,
                max_points=max_points
            )
            
            # Get student name from student object (from profile search)
            student_name = student.name or f"Student_{student.id}"
            # Get course name from course object
            course_name = course.name or f"Course_{course.id}"
            
            # Build grade explanation from requirement grades
            explanations = []
            for req_grade in evaluation_result.requirement_grades:
                explanations.append(
                    f"{req_grade.requirement}: {req_grade.explanation} (Grade: {req_grade.grade})"
                )
            if evaluation_result.summary:
                explanations.append(f"\nSummary: {evaluation_result.summary}")
            grade_explanation = "\n".join(explanations)
            
            # Write to CSV using existing GradingReport
            self.report.write_result(
                student_name=student_name,
                course_name=course_name,
                coursework_name=coursework.title,
                grade=final_grade.scaled_grade,
                grade_explanation=grade_explanation,
                requirement_grades=evaluation_result.requirement_grades
            )
            
            self.logger.info(
                f"Successfully persisted grade to CSV: {final_grade.scaled_grade}/{final_grade.max_points}"
            )
            
            return GradeResult(
                final_grade=final_grade,
                persisted_to=['csv'],
                success=True
            )
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error persisting grade to CSV: {error_msg}")
            return GradeResult(
                final_grade=self.calculate_final_grade(0.0, request.coursework.max_points or 100.0),
                persisted_to=[],
                success=False,
                error=error_msg
            )


