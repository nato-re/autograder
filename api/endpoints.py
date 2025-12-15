"""
API endpoint definitions.

This module defines request/response models for the web API.
Note: FastAPI endpoints are now in api/app.py using Pydantic schemas from api/schemas.py
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from ..models import PipelineResult


@dataclass
class GradeRequest:
    """API request model for grading (legacy, use schemas.GradeRequestSchema)"""
    submission_id: str
    course_id: str
    coursework_id: str
    student_id: str
    config_path: Optional[str] = None
    config_data: Optional[Dict[str, Any]] = None


@dataclass
class GradeResponse:
    """API response model for grading (legacy, use schemas.GradeResponseSchema)"""
    success: bool
    result: Optional[PipelineResult] = None
    error: Optional[str] = None


@dataclass
class BatchGradeRequest:
    """API request model for batch grading (legacy, use schemas.BatchGradeRequestSchema)"""
    submissions: List[Dict[str, str]]  # List of submission dicts
    config_path: Optional[str] = None
    config_data: Optional[Dict[str, Any]] = None


@dataclass
class BatchGradeResponse:
    """API response model for batch grading (legacy, use schemas.BatchGradeResponseSchema)"""
    success: bool
    results: List[PipelineResult] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

