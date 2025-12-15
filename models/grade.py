"""
Data models for the Grade step of the grading pipeline.
"""

from dataclasses import dataclass
from typing import List, Optional
from .evaluate import EvaluationResult
from .submission import Course, Coursework, Submission, Student


@dataclass
class FinalGrade:
    """Final calculated grade"""
    raw_grade: float  # Grade from evaluation
    scaled_grade: float  # Scaled to max_points
    max_points: float
    percentage: float
    
    @staticmethod
    def from_dict(data: dict) -> 'FinalGrade':
        """Create FinalGrade from dictionary"""
        return FinalGrade(
            raw_grade=float(data.get('raw_grade', 0)),
            scaled_grade=float(data.get('scaled_grade', 0)),
            max_points=float(data.get('max_points', 0)),
            percentage=float(data.get('percentage', 0))
        )
    
    def to_dict(self) -> dict:
        """Convert FinalGrade to dictionary"""
        return {
            'raw_grade': self.raw_grade,
            'scaled_grade': self.scaled_grade,
            'max_points': self.max_points,
            'percentage': self.percentage
        }


@dataclass
class GradeRequest:
    """Input for grade step"""
    evaluation_result: EvaluationResult
    coursework: Coursework
    submission: Submission
    student: Student
    course: Course
    
    @staticmethod
    def from_dict(data: dict) -> 'GradeRequest':
        """Create GradeRequest from dictionary"""
        from .evaluate import EvaluationResult
        from .submission import Course, Coursework, Submission, Student
        return GradeRequest(
            evaluation_result=EvaluationResult.from_dict(data['evaluation_result']),
            coursework=Coursework.from_dict(data['coursework']),
            submission=Submission.from_dict(data['submission']),
            student=Student.from_dict(data.get('student', {})),
            course=Course.from_dict(data.get('course', {}))
        )
    
    def to_dict(self) -> dict:
        """Convert GradeRequest to dictionary"""
        return {
            'evaluation_result': self.evaluation_result.to_dict(),
            'coursework': self.coursework.to_dict(),
            'submission': self.submission.to_dict(),
            'student': self.student.to_dict(),
            'course': self.course.to_dict()
        }


@dataclass
class GradeResult:
    """Output from grade step"""
    final_grade: FinalGrade
    persisted_to: List[str]  # List of storage backends used
    success: bool = True
    error: Optional[str] = None
    
    @staticmethod
    def from_dict(data: dict) -> 'GradeResult':
        """Create GradeResult from dictionary"""
        return GradeResult(
            final_grade=FinalGrade.from_dict(data['final_grade']),
            persisted_to=data.get('persisted_to', []),
            success=data.get('success', True),
            error=data.get('error')
        )
    
    def to_dict(self) -> dict:
        """Convert GradeResult to dictionary"""
        return {
            'final_grade': self.final_grade.to_dict(),
            'persisted_to': self.persisted_to,
            'success': self.success,
            'error': self.error
        }


