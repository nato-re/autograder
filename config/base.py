"""
Base configuration class for grading pipelines.
"""

from typing import Optional, Dict, Any
from ..fetch import FetchStrategy
from ..evaluate import EvaluateStrategy
from ..grade import GradeStrategy
from ..utils.errors import ConfigurationError
from ..utils.validation import validate_required_fields
from ..utils.logger import get_logger

logger = get_logger(__name__)


class GradingConfig:
    """
    Configuration class for grading pipelines.
    
    Defines which strategies to use for fetch, evaluate, and grade steps.
    """
    
    def __init__(
        self,
        fetch_strategy: FetchStrategy,
        evaluate_strategy: EvaluateStrategy,
        grade_strategy: GradeStrategy,
        name: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize grading configuration.
        
        Args:
            fetch_strategy: Strategy for fetching submissions
            evaluate_strategy: Strategy for evaluating submissions
            grade_strategy: Strategy for grading and persisting results
            name: Optional name for this configuration
            description: Optional description
            metadata: Optional metadata dictionary
        """
        self.fetch_strategy = fetch_strategy
        self.evaluate_strategy = evaluate_strategy
        self.grade_strategy = grade_strategy
        self.name = name or "Unnamed Config"
        self.description = description
        self.metadata = metadata or {}
        self.logger = get_logger(__name__)
    
    def validate(self) -> None:
        """
        Validate the configuration.
        
        Raises:
            ConfigurationError if configuration is invalid
        """
        if self.fetch_strategy is None:
            raise ConfigurationError("fetch_strategy is required")
        if self.evaluate_strategy is None:
            raise ConfigurationError("evaluate_strategy is required")
        if self.grade_strategy is None:
            raise ConfigurationError("grade_strategy is required")
        
        # Validate strategy types
        from ..fetch.base import FetchStrategy as BaseFetchStrategy
        from ..evaluate.base import EvaluateStrategy as BaseEvaluateStrategy
        from ..grade.base import GradeStrategy as BaseGradeStrategy
        
        if not isinstance(self.fetch_strategy, BaseFetchStrategy):
            raise ConfigurationError(
                f"fetch_strategy must be an instance of FetchStrategy, "
                f"got {type(self.fetch_strategy).__name__}"
            )
        if not isinstance(self.evaluate_strategy, BaseEvaluateStrategy):
            raise ConfigurationError(
                f"evaluate_strategy must be an instance of EvaluateStrategy, "
                f"got {type(self.evaluate_strategy).__name__}"
            )
        if not isinstance(self.grade_strategy, BaseGradeStrategy):
            raise ConfigurationError(
                f"grade_strategy must be an instance of GradeStrategy, "
                f"got {type(self.grade_strategy).__name__}"
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.
        
        Note: This is a simplified representation. Full serialization
        would require strategy serialization which is complex.
        
        Returns:
            Dictionary representation
        """
        return {
            'name': self.name,
            'description': self.description,
            'metadata': self.metadata,
            'fetch_strategy': {
                'type': type(self.fetch_strategy).__name__
            },
            'evaluate_strategy': {
                'type': type(self.evaluate_strategy).__name__
            },
            'grade_strategy': {
                'type': type(self.grade_strategy).__name__
            }
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'GradingConfig':
        """
        Create configuration from dictionary.
        
        Note: This requires strategy factory methods to instantiate strategies.
        For full deserialization, use ConfigLoader instead.
        
        Args:
            data: Dictionary representation
        
        Returns:
            GradingConfig instance
        """
        # This is a placeholder - full implementation would require
        # strategy factory methods
        raise NotImplementedError(
            "Use ConfigLoader.from_file() or ConfigLoader.from_dict() instead"
        )


