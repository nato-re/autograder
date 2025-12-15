"""
Data models for the Evaluate step of the grading pipeline.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from .fetch import ExtractedSubmission


@dataclass
class RequirementGrade:
    """Individual requirement grading"""
    requirement: str
    grade: float
    explanation: str
    max_grade: Optional[float] = None
    
    @staticmethod
    def from_dict(data: dict) -> 'RequirementGrade':
        """Create RequirementGrade from dictionary"""
        return RequirementGrade(
            requirement=data.get('requirement', ''),
            grade=float(data.get('grade', 0)),
            explanation=data.get('explanation', ''),
            max_grade=data.get('max_grade')
        )
    
    def to_dict(self) -> dict:
        """Convert RequirementGrade to dictionary"""
        return {
            'requirement': self.requirement,
            'grade': self.grade,
            'explanation': self.explanation,
            'max_grade': self.max_grade
        }


@dataclass
class LLMResponse:
    """Raw LLM response"""
    raw_text: str
    parsed_data: Dict[str, Any]
    model: str
    provider: str
    
    @staticmethod
    def from_dict(data: dict) -> 'LLMResponse':
        """Create LLMResponse from dictionary"""
        return LLMResponse(
            raw_text=data.get('raw_text', ''),
            parsed_data=data.get('parsed_data', {}),
            model=data.get('model', ''),
            provider=data.get('provider', '')
        )
    
    def to_dict(self) -> dict:
        """Convert LLMResponse to dictionary"""
        return {
            'raw_text': self.raw_text,
            'parsed_data': self.parsed_data,
            'model': self.model,
            'provider': self.provider
        }


@dataclass
class EvaluationRequest:
    """Input for evaluate step"""
    extracted_submission: ExtractedSubmission
    requirements: str  # Requirements text
    prompt_template: Optional[str] = None
    
    @staticmethod
    def from_dict(data: dict) -> 'EvaluationRequest':
        """Create EvaluationRequest from dictionary"""
        from .fetch import ExtractedSubmission
        return EvaluationRequest(
            extracted_submission=ExtractedSubmission.from_dict(data['extracted_submission']),
            requirements=data.get('requirements', ''),
            prompt_template=data.get('prompt_template')
        )
    
    def to_dict(self) -> dict:
        """Convert EvaluationRequest to dictionary"""
        return {
            'extracted_submission': self.extracted_submission.to_dict(),
            'requirements': self.requirements,
            'prompt_template': self.prompt_template
        }


@dataclass
class EvaluationResult:
    """Output from evaluate step"""
    requirement_grades: List[RequirementGrade]
    total_grade: float
    summary: Optional[str] = None
    llm_response: Optional[LLMResponse] = None
    success: bool = True
    error: Optional[str] = None
    
    @staticmethod
    def from_dict(data: dict) -> 'EvaluationResult':
        """Create EvaluationResult from dictionary"""
        requirement_grades = [
            RequirementGrade.from_dict(rg) 
            for rg in data.get('requirement_grades', [])
        ]
        llm_response = None
        if data.get('llm_response'):
            llm_response = LLMResponse.from_dict(data['llm_response'])
        
        return EvaluationResult(
            requirement_grades=requirement_grades,
            summary=data.get('summary'),
            total_grade=float(data.get('total_grade', 0)),
            llm_response=llm_response,
            success=data.get('success', True),
            error=data.get('error')
        )
    
    def to_dict(self) -> dict:
        """Convert EvaluationResult to dictionary"""
        return {
            'requirement_grades': [rg.to_dict() for rg in self.requirement_grades],
            'summary': self.summary,
            'total_grade': self.total_grade,
            'llm_response': self.llm_response.to_dict() if self.llm_response else None,
            'success': self.success,
            'error': self.error
        }


