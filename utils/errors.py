"""
Custom exception classes for the autograder system.
"""


class AutograderError(Exception):
    """Base exception for all autograder errors"""
    pass


class FetchError(AutograderError):
    """Error during fetch step"""
    pass


class EvaluateError(AutograderError):
    """Error during evaluate step"""
    pass


class GradeError(AutograderError):
    """Error during grade step"""
    pass


class ConfigurationError(AutograderError):
    """Error in configuration"""
    pass


