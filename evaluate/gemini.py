"""
Gemini evaluate strategy implementation.
"""

from typing import Optional
from .base import EvaluateStrategy
from ..models import EvaluationRequest, EvaluationResult, RequirementGrade, LLMResponse
from ..utils.errors import EvaluateError
from ..utils.logger import get_logger
from .components import FileFilterStrategy, RequirementsExtractor, PromptBuilder

logger = get_logger(__name__)


class GeminiEvaluateStrategy(EvaluateStrategy):
    """
    Evaluate strategy using Google Gemini API.
    
    Wraps the existing GeminiService to work with the new data models.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        project_type: str = "Laravel",
        file_filter: Optional[FileFilterStrategy] = None,
        requirements_extractor: Optional[RequirementsExtractor] = None,
        prompt_builder: Optional[PromptBuilder] = None,
        template_path: Optional[str] = None
    ):
        """
        Initialize Gemini evaluate strategy.
        
        Args:
            api_key: Gemini API key (if None, loads from .env)
            model_name: Gemini model name (if None, loads from .env)
            project_type: Type of project (e.g., "Laravel", "iOS")
            file_filter: File filter strategy (auto-selected if None)
            requirements_extractor: Requirements extractor (creates new if None)
            prompt_builder: Prompt builder (creates new if None)
            template_path: Optional path to custom prompt template
        """
        # Import file filter strategies
        from .components.file_filter import (
            LaravelFileFilterStrategy,
            IOSFileFilterStrategy,
            GenericFileFilterStrategy
        )
        
        # Auto-select file filter if not provided
        if file_filter is None:
            if project_type.lower() == "laravel":
                file_filter = LaravelFileFilterStrategy()
            elif project_type.lower() == "ios":
                file_filter = IOSFileFilterStrategy()
            else:
                file_filter = GenericFileFilterStrategy()
        
        # Lazy import to avoid circular dependency - import directly from gemini module
        from ..integrations.google.gemini import GeminiService
        
        # Initialize GeminiService with file filter
        self.gemini_service = GeminiService(
            api_key=api_key,
            model_name=model_name,
            template_path=template_path,
            project_type=project_type,
            file_filter_strategy=file_filter,
            requirements_extractor=requirements_extractor,
            prompt_builder=prompt_builder
        )
        
        self.file_filter = file_filter
        self.requirements_extractor = requirements_extractor or RequirementsExtractor()
        self.prompt_builder = prompt_builder or PromptBuilder(project_type=project_type, template_path=template_path)
        self.project_type = project_type
        self.logger = get_logger(__name__)
    
    def evaluate(self, request: EvaluationRequest) -> EvaluationResult:
        """
        Evaluate a submission using Gemini API.
        
        Args:
            request: EvaluationRequest with extracted submission and requirements
        
        Returns:
            EvaluationResult with requirement grades and summary
        
        Raises:
            EvaluateError if evaluation fails
        """
        try:
            extracted_submission = request.extracted_submission
            requirements = request.requirements
            custom_template = request.prompt_template
            
            self.logger.info(
                f"Evaluating submission {extracted_submission.submission.id} "
                f"using Gemini API (model: {self.gemini_service.model_name})"
            )
            
            # Use existing GeminiService to grade submission
            # It handles file extraction, prompt building, and API calls
            zip_file_path = extracted_submission.archive_path
            extracted_dir = extracted_submission.extracted_dir
            
            if not zip_file_path:
                # If no archive path, we need to work with extracted directory
                # For now, we'll require archive path
                raise EvaluateError("Archive path required for Gemini evaluation")
            
            # Call existing grade_submission method
            grading_result = self.gemini_service.grade_submission(
                zip_file_path=zip_file_path,
                coursework_description=requirements,
                extracted_dir=extracted_dir,
                custom_template=custom_template
            )
            
            # Convert result to EvaluationResult
            requirement_grades = []
            raw_response = grading_result.get('raw_response', {})
            
            if raw_response and 'requirements' in raw_response:
                for req in raw_response['requirements']:
                    requirement_grades.append(
                        RequirementGrade(
                            requirement=req.get('requirement', 'Unknown'),
                            grade=float(req.get('grade', 0)),
                            explanation=req.get('explanation', ''),
                            max_grade=None
                        )
                    )
            
            # Create LLMResponse
            llm_response = LLMResponse(
                raw_text="",  # Not available from GeminiService
                parsed_data=raw_response,
                model=self.gemini_service.model_name,
                provider="gemini"
            )
            
            # Create EvaluationResult
            evaluation_result = EvaluationResult(
                requirement_grades=requirement_grades,
                summary=raw_response.get('summary'),
                total_grade=grading_result.get('grade', 0.0),
                llm_response=llm_response,
                success=True
            )
            
            self.logger.info(
                f"Successfully evaluated submission {extracted_submission.submission.id}: "
                f"total grade {evaluation_result.total_grade}"
            )
            
            return evaluation_result
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error evaluating submission: {error_msg}")
            return EvaluationResult(
                requirement_grades=[],
                total_grade=0.0,
                success=False,
                error=error_msg
            )


