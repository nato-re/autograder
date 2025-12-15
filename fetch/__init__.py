"""
Fetch strategies for downloading and extracting submissions from LMS.
"""

from .base import FetchStrategy
from .classroom import ClassroomFetchStrategy

__all__ = [
    'FetchStrategy',
    'ClassroomFetchStrategy',
]


