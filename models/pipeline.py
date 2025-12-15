"""
Data models for the complete grading pipeline.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from enum import Enum
from .submission import Submission
from .fetch import FetchResult
from .evaluate import EvaluationResult
from .grade import GradeResult


class ProcessingStatus(Enum):
    """Processing status enum"""
    NEW = "NEW"
    FETCHED = "FETCHED"
    EVALUATED = "EVALUATED"
    GRADED = "GRADED"
    ERROR = "ERROR"


@dataclass
class PipelineError:
    """Error information"""
    step: str  # "fetch", "evaluate", "grade"
    error_type: str
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    
    @staticmethod
    def from_dict(data: dict) -> 'PipelineError':
        """Create PipelineError from dictionary"""
        return PipelineError(
            step=data.get('step', ''),
            error_type=data.get('error_type', ''),
            message=data.get('message', ''),
            details=data.get('details', {})
        )
    
    def to_dict(self) -> dict:
        """Convert PipelineError to dictionary"""
        return {
            'step': self.step,
            'error_type': self.error_type,
            'message': self.message,
            'details': self.details
        }


@dataclass
class PipelineResult:
    """Complete pipeline result"""
    submission: Submission
    status: ProcessingStatus
    fetch_result: Optional[FetchResult] = None
    evaluation_result: Optional[EvaluationResult] = None
    grade_result: Optional[GradeResult] = None
    error: Optional[PipelineError] = None
    processing_time: Optional[float] = None  # seconds
    
    @staticmethod
    def from_dict(data: dict) -> 'PipelineResult':
        """Create PipelineResult from dictionary"""
        from .submission import Submission
        from .fetch import FetchResult
        from .evaluate import EvaluationResult
        from .grade import GradeResult
        
        status = ProcessingStatus(data.get('status', 'NEW'))
        
        fetch_result = None
        if data.get('fetch_result'):
            fetch_result = FetchResult.from_dict(data['fetch_result'])
        
        evaluation_result = None
        if data.get('evaluation_result'):
            evaluation_result = EvaluationResult.from_dict(data['evaluation_result'])
        
        grade_result = None
        if data.get('grade_result'):
            grade_result = GradeResult.from_dict(data['grade_result'])
        
        error = None
        if data.get('error'):
            error = PipelineError.from_dict(data['error'])
        
        return PipelineResult(
            submission=Submission.from_dict(data['submission']),
            status=status,
            fetch_result=fetch_result,
            evaluation_result=evaluation_result,
            grade_result=grade_result,
            error=error,
            processing_time=data.get('processing_time')
        )
    
    def to_dict(self) -> dict:
        """Convert PipelineResult to dictionary"""
        result = {
            'submission': self.submission.to_dict(),
            'status': self.status.value,
            'processing_time': self.processing_time
        }
        
        if self.fetch_result:
            result['fetch_result'] = self.fetch_result.to_dict()
        if self.evaluation_result:
            result['evaluation_result'] = self.evaluation_result.to_dict()
        if self.grade_result:
            result['grade_result'] = self.grade_result.to_dict()
        if self.error:
            result['error'] = self.error.to_dict()
        
        return result


