"""
Tests for the FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from .api.app import app, get_runner
from .api.schemas import (
    GradeRequestSchema,
    SubmissionSchema,
    CourseSchema,
    CourseworkSchema,
    StudentSchema
)
from .models.pipeline import ProcessingStatus, PipelineResult
from .models.submission import Submission
from .models.grade import GradeResult, FinalGrade


@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)


@pytest.fixture
def mock_runner():
    """Create a mock GradingRunner"""
    runner = Mock()
    return runner


@pytest.fixture
def sample_grade_request():
    """Sample grade request for testing"""
    return GradeRequestSchema(
        submission=SubmissionSchema(
            id="submission_1",
            course_id="course_1",
            coursework_id="coursework_1",
            student_id="student_1",
            state="TURNED_IN"
        ),
        course=CourseSchema(
            id="course_1",
            name="Test Course"
        ),
        coursework=CourseworkSchema(
            id="coursework_1",
            course_id="course_1",
            title="Test Assignment",
            max_points=10.0
        ),
        student=StudentSchema(
            id="student_1",
            name="Test Student"
        )
    )


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@patch('refactor_autograder.api.app.get_runner')
def test_grade_submission_success(mock_get_runner, client, sample_grade_request, mock_runner):
    """Test successful grade submission"""
    # Mock the pipeline result
    mock_submission = Submission(
        id="submission_1",
        course_id="course_1",
        coursework_id="coursework_1",
        student_id="student_1",
        state="TURNED_IN"
    )
    
    mock_final_grade = FinalGrade(
        raw_grade=8.0,
        scaled_grade=8.0,
        max_points=10.0
    )
    
    mock_grade_result = GradeResult(
        success=True,
        final_grade=mock_final_grade
    )
    
    mock_pipeline_result = PipelineResult(
        submission=mock_submission,
        status=ProcessingStatus.GRADED,
        grade_result=mock_grade_result,
        processing_time=1.5
    )
    
    mock_runner.grade.return_value = mock_pipeline_result
    mock_get_runner.return_value = mock_runner
    
    response = client.post("/grade", json=sample_grade_request.dict())
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["status"] == "GRADED"
    assert data["grade"] == 8.0
    assert data["max_points"] == 10.0


@patch('refactor_autograder.api.app.get_runner')
def test_grade_submission_error(mock_get_runner, client, sample_grade_request, mock_runner):
    """Test grade submission with error"""
    mock_submission = Submission(
        id="submission_1",
        course_id="course_1",
        coursework_id="coursework_1",
        student_id="student_1",
        state="TURNED_IN"
    )
    
    mock_pipeline_result = PipelineResult(
        submission=mock_submission,
        status=ProcessingStatus.ERROR,
        processing_time=0.5
    )
    
    mock_runner.grade.return_value = mock_pipeline_result
    mock_get_runner.return_value = mock_runner
    
    response = client.post("/grade", json=sample_grade_request.dict())
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False
    assert data["status"] == "ERROR"


@patch('refactor_autograder.api.app.get_runner')
def test_grade_submission_config_error(mock_get_runner, client, sample_grade_request):
    """Test grade submission with configuration error"""
    from .utils.errors import ConfigurationError
    
    mock_get_runner.side_effect = ConfigurationError("Invalid configuration")
    
    response = client.post("/grade", json=sample_grade_request.dict())
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data


def test_batch_grade_endpoint(client, sample_grade_request):
    """Test batch grade endpoint structure"""
    batch_request = {
        "items": [sample_grade_request.dict()],
        "config_path": None
    }
    
    # This will fail without proper mocking, but tests the endpoint exists
    response = client.post("/grade/batch", json=batch_request)
    # Should return 400 or 500 depending on configuration
    assert response.status_code in [400, 500]

