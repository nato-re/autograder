"""
Google services integration (Classroom, Drive, Gemini).
"""

from .auth import GoogleAuthenticator
from .classroom import ClassroomService
# GeminiService is imported lazily to avoid circular dependencies

__all__ = [
    'GoogleAuthenticator',
    'ClassroomService',
    'GeminiService',
]


def __getattr__(name: str):
    """Lazy import for GeminiService to avoid circular dependencies"""
    if name == 'GeminiService':
        from .gemini import GeminiService
        return GeminiService
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

