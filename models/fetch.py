"""
Data models for the Fetch step of the grading pipeline.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from .submission import Submission, Course, Coursework, Student


@dataclass
class FetchRequest:
    """Input for fetch step"""
    submission: Submission
    course: Course
    coursework: Coursework
    student: Student
    
    @staticmethod
    def from_dict(data: dict) -> 'FetchRequest':
        """Create FetchRequest from dictionary"""
        return FetchRequest(
            submission=Submission.from_dict(data['submission']),
            course=Course.from_dict(data['course']),
            coursework=Coursework.from_dict(data['coursework']),
            student=Student.from_dict(data['student'])
        )
    
    def to_dict(self) -> dict:
        """Convert FetchRequest to dictionary"""
        return {
            'submission': self.submission.to_dict(),
            'course': self.course.to_dict(),
            'coursework': self.coursework.to_dict(),
            'student': self.student.to_dict()
        }


@dataclass
class ExtractedSubmission:
    """Extracted submission data"""
    submission: Submission
    extracted_dir: str  # Path to extracted files
    archive_path: Optional[str] = None  # Original archive path
    files: List[str] = field(default_factory=list)  # List of extracted files
    
    @staticmethod
    def from_dict(data: dict) -> 'ExtractedSubmission':
        """Create ExtractedSubmission from dictionary"""
        return ExtractedSubmission(
            submission=Submission.from_dict(data['submission']),
            extracted_dir=data.get('extracted_dir', ''),
            archive_path=data.get('archive_path'),
            files=data.get('files', [])
        )
    
    def to_dict(self) -> dict:
        """Convert ExtractedSubmission to dictionary"""
        return {
            'submission': self.submission.to_dict(),
            'extracted_dir': self.extracted_dir,
            'archive_path': self.archive_path,
            'files': self.files
        }


@dataclass
class FetchResult:
    """Output from fetch step"""
    extracted_submission: ExtractedSubmission
    success: bool = True
    error: Optional[str] = None
    
    @staticmethod
    def from_dict(data: dict) -> 'FetchResult':
        """Create FetchResult from dictionary"""
        return FetchResult(
            extracted_submission=ExtractedSubmission.from_dict(data['extracted_submission']),
            success=data.get('success', True),
            error=data.get('error')
        )
    
    def to_dict(self) -> dict:
        """Convert FetchResult to dictionary"""
        return {
            'extracted_submission': self.extracted_submission.to_dict(),
            'success': self.success,
            'error': self.error
        }


