"""
Validation utilities for configuration and data.
"""

from typing import Any, Dict, List, Optional
from .errors import ConfigurationError


def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> None:
    """
    Validate that required fields are present in data.
    
    Args:
        data: Dictionary to validate
        required_fields: List of required field names
    
    Raises:
        ConfigurationError if any required field is missing
    """
    missing = [field for field in required_fields if field not in data or data[field] is None]
    if missing:
        raise ConfigurationError(f"Missing required fields: {', '.join(missing)}")


def validate_type(value: Any, expected_type: type, field_name: str) -> None:
    """
    Validate that a value is of the expected type.
    
    Args:
        value: Value to validate
        expected_type: Expected type
        field_name: Name of the field (for error messages)
    
    Raises:
        ConfigurationError if type doesn't match
    """
    if not isinstance(value, expected_type):
        raise ConfigurationError(
            f"Field '{field_name}' must be of type {expected_type.__name__}, "
            f"got {type(value).__name__}"
        )


