"""
Base interface for fetch strategies.
"""

from abc import ABC, abstractmethod
from ..models import FetchRequest, FetchResult
from ..utils.errors import FetchError


class FetchStrategy(ABC):
    """
    Abstract base class for fetch strategies.
    
    Fetch strategies handle downloading and extracting student submissions
    from various LMS providers.
    """
    
    @abstractmethod
    def fetch(self, request: FetchRequest) -> FetchResult:
        """
        Fetch and extract a submission.
        
        Args:
            request: FetchRequest with submission, course, coursework, and student info
        
        Returns:
            FetchResult with extracted submission data
        
        Raises:
            FetchError if fetching fails
        """
        pass


