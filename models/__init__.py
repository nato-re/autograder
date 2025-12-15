"""
Data models for the autograder system.

All models are LMS-agnostic and LLM-agnostic, using dataclasses and from_dict methods.
"""

from .submission import Student, Course, Coursework, Submission
from .fetch import FetchRequest, ExtractedSubmission, FetchResult
from .evaluate import RequirementGrade, LLMResponse, EvaluationRequest, EvaluationResult
from .grade import FinalGrade, GradeRequest, GradeResult
from .pipeline import ProcessingStatus, PipelineError, PipelineResult

__all__ = [
    # Core domain models
    'Student',
    'Course',
    'Coursework',
    'Submission',
    # Fetch models
    'FetchRequest',
    'ExtractedSubmission',
    'FetchResult',
    # Evaluate models
    'RequirementGrade',
    'LLMResponse',
    'EvaluationRequest',
    'EvaluationResult',
    # Grade models
    'FinalGrade',
    'GradeRequest',
    'GradeResult',
    # Pipeline models
    'ProcessingStatus',
    'PipelineError',
    'PipelineResult',
]


