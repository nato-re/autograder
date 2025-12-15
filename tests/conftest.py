"""
Pytest configuration and fixtures for testing.
"""

import pytest
import os
import tempfile
from pathlib import Path
from typing import Generator

# Add parent directory to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from .models import Submission, Course, Coursework, Student
from .api.runner import GradingRunner
from .config import GradingConfig


@pytest.fixture
def temp_dir() -> Generator[str, None, None]:
    """Create a temporary directory for tests"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_student() -> Student:
    """Sample student for testing"""
    return Student(
        id="student_1",
        name="Test Student",
        email="test@example.com"
    )


@pytest.fixture
def sample_course() -> Course:
    """Sample course for testing"""
    return Course(
        id="course_1",
        name="Test Course",
        description="A test course"
    )


@pytest.fixture
def sample_coursework() -> Coursework:
    """Sample coursework for testing"""
    return Coursework(
        id="coursework_1",
        course_id="course_1",
        title="Test Assignment",
        description="Complete the assignment",
        max_points=10.0
    )


@pytest.fixture
def sample_submission() -> Submission:
    """Sample submission for testing"""
    return Submission(
        id="submission_1",
        course_id="course_1",
        coursework_id="coursework_1",
        student_id="student_1",
        state="TURNED_IN"
    )


@pytest.fixture
def test_config_path(temp_dir: str) -> str:
    """Create a test config file"""
    config_content = """{
  "fetch": {
    "type": "classroom",
    "temp_dir": "tmp/autograder"
  },
  "evaluate": {
    "type": "gemini",
    "project_type": "Laravel",
    "file_filter": {"type": "laravel"}
  },
  "grade": {
    "type": "csv",
    "report_path": "reports/grading.csv"
  }
}"""
    config_path = os.path.join(temp_dir, "test_config.json")
    with open(config_path, "w") as f:
        f.write(config_content)
    return config_path

