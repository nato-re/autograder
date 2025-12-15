"""
Grading runner for API usage.

Provides a simple interface to execute grading pipelines with configurations.
"""

from typing import Union, Optional
from ..config import GradingConfig, ConfigLoader
from ..core import GradingPipeline
from ..models import Submission, Course, Coursework, Student, PipelineResult
from ..utils.errors import ConfigurationError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class GradingRunner:
    """
    Runner for executing grading pipelines.
    
    Accepts configurations in multiple formats and executes the grading process.
    """
    
    def __init__(self, config: Union[GradingConfig, str]):
        """
        Initialize grading runner.
        
        Args:
            config: GradingConfig instance or path to config file (Python/JSON/YAML/TOML)
        """
        if isinstance(config, str):
            # Load from file
            self.config = ConfigLoader.from_file(config)
        elif isinstance(config, GradingConfig):
            self.config = config
            self.config.validate()
        else:
            raise ConfigurationError(
                f"config must be GradingConfig instance or file path, got {type(config).__name__}"
            )
        
        # Create pipeline
        self.pipeline = GradingPipeline(
            fetch_strategy=self.config.fetch_strategy,
            evaluate_strategy=self.config.evaluate_strategy,
            grade_strategy=self.config.grade_strategy
        )
        self.logger = get_logger(__name__)
    
    def grade(
        self,
        submission: Submission,
        course: Course,
        coursework: Coursework,
        student: Student
    ) -> PipelineResult:
        """
        Grade a single submission.
        
        Args:
            submission: Submission to grade
            course: Course information
            coursework: Coursework information
            student: Student information
        
        Returns:
            PipelineResult with complete processing information
        """
        self.logger.info(f"Starting grading for submission {submission.id}")
        result = self.pipeline.process(submission, course, coursework, student)
        return result
    
    def grade_batch(
        self,
        submissions: list[tuple[Submission, Course, Coursework, Student]]
    ) -> list[PipelineResult]:
        """
        Grade multiple submissions.
        
        Args:
            submissions: List of tuples (submission, course, coursework, student)
        
        Returns:
            List of PipelineResult objects
        """
        results = []
        for submission, course, coursework, student in submissions:
            result = self.grade(submission, course, coursework, student)
            results.append(result)
        return results


