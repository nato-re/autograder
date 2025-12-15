"""
Tests for Pydantic schemas.
"""

import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.schemas import (
    SubmissionSchema,
    CourseSchema,
    CourseworkSchema,
    StudentSchema,
    GradeRequestSchema
)
from models.submission import Submission, Course, Coursework, Student


def test_submission_schema_conversion():
    """Test Submission schema conversion"""
    submission = Submission(
        id="sub_1",
        course_id="course_1",
        coursework_id="cw_1",
        student_id="student_1",
        state="TURNED_IN",
        attachments=["file1.zip"],
        metadata={"key": "value"}
    )
    
    schema = SubmissionSchema.from_model(submission)
    assert schema.id == "sub_1"
    assert schema.state == "TURNED_IN"
    
    back_to_model = schema.to_model()
    assert back_to_model.id == submission.id
    assert back_to_model.state == submission.state


def test_course_schema_conversion():
    """Test Course schema conversion"""
    course = Course(
        id="course_1",
        name="Test Course",
        description="Description"
    )
    
    schema = CourseSchema.from_model(course)
    assert schema.id == "course_1"
    assert schema.name == "Test Course"
    
    back_to_model = schema.to_model()
    assert back_to_model.id == course.id
    assert back_to_model.name == course.name


def test_coursework_schema_conversion():
    """Test Coursework schema conversion"""
    coursework = Coursework(
        id="cw_1",
        course_id="course_1",
        title="Assignment",
        max_points=10.0
    )
    
    schema = CourseworkSchema.from_model(coursework)
    assert schema.id == "cw_1"
    assert schema.max_points == 10.0
    
    back_to_model = schema.to_model()
    assert back_to_model.id == coursework.id
    assert back_to_model.max_points == coursework.max_points


def test_student_schema_conversion():
    """Test Student schema conversion"""
    student = Student(
        id="student_1",
        name="John Doe",
        email="john@example.com"
    )
    
    schema = StudentSchema.from_model(student)
    assert schema.id == "student_1"
    assert schema.name == "John Doe"
    
    back_to_model = schema.to_model()
    assert back_to_model.id == student.id
    assert back_to_model.name == student.name


def test_grade_request_schema():
    """Test GradeRequestSchema validation"""
    request = GradeRequestSchema(
        submission=SubmissionSchema(
            id="sub_1",
            course_id="course_1",
            coursework_id="cw_1",
            student_id="student_1",
            state="TURNED_IN"
        ),
        course=CourseSchema(id="course_1", name="Course"),
        coursework=CourseworkSchema(
            id="cw_1",
            course_id="course_1",
            title="Assignment"
        ),
        student=StudentSchema(id="student_1", name="Student")
    )
    
    assert request.submission.id == "sub_1"
    assert request.course.id == "course_1"
    assert request.config_path is None

