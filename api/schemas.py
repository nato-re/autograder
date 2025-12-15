"""
Pydantic schemas for FastAPI request/response models.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from ..models import Submission, Course, Coursework, Student


class SubmissionSchema(BaseModel):
    """Submission schema for API"""
    id: str
    course_id: str
    coursework_id: str
    student_id: str
    state: str
    submitted_at: Optional[str] = None
    attachments: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @classmethod
    def from_model(cls, submission: Submission) -> 'SubmissionSchema':
        """Create from Submission model"""
        return cls(
            id=submission.id,
            course_id=submission.course_id,
            coursework_id=submission.coursework_id,
            student_id=submission.student_id,
            state=submission.state,
            submitted_at=submission.submitted_at,
            attachments=submission.attachments,
            metadata=submission.metadata
        )
    
    def to_model(self) -> Submission:
        """Convert to Submission model"""
        return Submission(
            id=self.id,
            course_id=self.course_id,
            coursework_id=self.coursework_id,
            student_id=self.student_id,
            state=self.state,
            submitted_at=self.submitted_at,
            attachments=self.attachments,
            metadata=self.metadata
        )


class CourseSchema(BaseModel):
    """Course schema for API"""
    id: str
    name: Optional[str] = None
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @classmethod
    def from_model(cls, course: Course) -> 'CourseSchema':
        """Create from Course model"""
        return cls(
            id=course.id,
            name=course.name,
            description=course.description,
            metadata=course.metadata
        )
    
    def to_model(self) -> Course:
        """Convert to Course model"""
        return Course(
            id=self.id,
            name=self.name,
            description=self.description,
            metadata=self.metadata
        )


class CourseworkSchema(BaseModel):
    """Coursework schema for API"""
    id: str
    course_id: str
    title: str
    description: Optional[str] = None
    max_points: Optional[float] = None
    due_date: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @classmethod
    def from_model(cls, coursework: Coursework) -> 'CourseworkSchema':
        """Create from Coursework model"""
        return cls(
            id=coursework.id,
            course_id=coursework.course_id,
            title=coursework.title,
            description=coursework.description,
            max_points=coursework.max_points,
            due_date=coursework.due_date,
            metadata=coursework.metadata
        )
    
    def to_model(self) -> Coursework:
        """Convert to Coursework model"""
        return Coursework(
            id=self.id,
            course_id=self.course_id,
            title=self.title,
            description=self.description,
            max_points=self.max_points,
            due_date=self.due_date,
            metadata=self.metadata
        )


class StudentSchema(BaseModel):
    """Student schema for API"""
    id: str
    name: Optional[str] = None
    email: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @classmethod
    def from_model(cls, student: Student) -> 'StudentSchema':
        """Create from Student model"""
        return cls(
            id=student.id,
            name=student.name,
            email=student.email,
            metadata=student.metadata
        )
    
    def to_model(self) -> Student:
        """Convert to Student model"""
        return Student(
            id=self.id,
            name=self.name,
            email=self.email,
            metadata=self.metadata
        )


class GradeRequestSchema(BaseModel):
    """Request schema for grading a submission"""
    submission: SubmissionSchema
    course: CourseSchema
    coursework: CourseworkSchema
    student: StudentSchema
    config_path: Optional[str] = None
    config_data: Optional[Dict[str, Any]] = None


class PipelineErrorSchema(BaseModel):
    """Pipeline error schema"""
    step: str
    error_type: str
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)


class GradeResponseSchema(BaseModel):
    """Response schema for grading"""
    success: bool
    status: str
    submission_id: str
    processing_time: Optional[float] = None
    grade: Optional[float] = None
    max_points: Optional[float] = None
    error: Optional[PipelineErrorSchema] = None
    result: Optional[Dict[str, Any]] = None


class BatchGradeItemSchema(BaseModel):
    """Single item in batch grade request"""
    submission: SubmissionSchema
    course: CourseSchema
    coursework: CourseworkSchema
    student: StudentSchema


class BatchGradeRequestSchema(BaseModel):
    """Request schema for batch grading"""
    items: List[BatchGradeItemSchema]
    config_path: Optional[str] = None
    config_data: Optional[Dict[str, Any]] = None


class BatchGradeResponseSchema(BaseModel):
    """Response schema for batch grading"""
    success: bool
    total: int
    successful: int
    failed: int
    results: List[GradeResponseSchema] = Field(default_factory=list)


class HealthResponseSchema(BaseModel):
    """Health check response"""
    status: str
    version: str


class BatchGradeByCourseFilterRequestSchema(BaseModel):
    """Request schema for batch grading by course filter"""
    course_name_filter: str = Field(..., description="Filter string to match course names (e.g., '3D2')")
    start_date: Optional[str] = Field(None, description="Start date for coursework filter (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date for coursework filter (YYYY-MM-DD)")
    submission_states: Optional[List[str]] = Field(None, description="Filter submissions by state (e.g., ['TURNED_IN'])")
    config_path: Optional[str] = Field(None, description="Path to grading configuration file")
    config_data: Optional[Dict[str, Any]] = Field(None, description="Grading configuration as dict")


class BatchGradeByCourseFilterResponseSchema(BaseModel):
    """Response schema for batch grading by course filter"""
    success: bool
    course_name_filter: str
    courses_found: int
    courseworks_found: int
    total_submissions: int
    successful: int
    failed: int
    courses_processed: List[Dict[str, Any]] = Field(default_factory=list)
    summary: Dict[str, Any] = Field(default_factory=dict)

