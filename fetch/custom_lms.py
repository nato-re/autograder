"""
Custom LMS fetch strategy implementation (for building custom LMS).
"""

from .base import FetchStrategy
from ..models import FetchRequest, FetchResult
from ..utils.errors import FetchError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CustomLMSFetchStrategy(FetchStrategy):
    """
    Fetch strategy for custom LMS implementations.
    
    This can be extended to support custom LMS backends.
    """
    
    def __init__(self, download_callback=None, extract_callback=None):
        """
        Initialize custom LMS fetch strategy.
        
        Args:
            download_callback: Function to download submission (takes FetchRequest, returns file path)
            extract_callback: Function to extract archive (takes file path, returns extract dir)
        """
        self.download_callback = download_callback
        self.extract_callback = extract_callback
        self.logger = get_logger(__name__)
    
    def fetch(self, request: FetchRequest) -> FetchResult:
        """
        Fetch and extract a submission using custom callbacks.
        
        Args:
            request: FetchRequest with submission, course, coursework, and student info
        
        Returns:
            FetchResult with extracted submission data
        
        Raises:
            FetchError if fetching fails
        """
        if not self.download_callback or not self.extract_callback:
            raise FetchError("Custom LMS callbacks not configured")
        
        try:
            # Use custom download callback
            archive_path = self.download_callback(request)
            
            # Use custom extract callback
            extract_dir = self.extract_callback(archive_path)
            
            # Create ExtractedSubmission
            from ..models import ExtractedSubmission
            extracted_submission = ExtractedSubmission(
                submission=request.submission,
                extracted_dir=extract_dir,
                archive_path=archive_path,
                files=[]  # Could be populated by extract_callback
            )
            
            return FetchResult(
                extracted_submission=extracted_submission,
                success=True
            )
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error fetching submission {request.submission.id}: {error_msg}")
            return FetchResult(
                extracted_submission=ExtractedSubmission(
                    submission=request.submission,
                    extracted_dir="",
                    archive_path=None,
                    files=[]
                ),
                success=False,
                error=error_msg
            )


