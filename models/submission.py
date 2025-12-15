"""
Core domain models for submissions, students, courses, and coursework.

These models are LMS-agnostic and can be used with any LMS provider.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List


@dataclass
class Student:
    """LMS-agnostic student representation"""
    id: str
    name: Optional[str] = None
    email: Optional[str] = None
    # Extensible: add LMS-specific fields via dict
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @staticmethod
    def from_dict(data: dict) -> 'Student':
        """Create Student from dictionary"""
        return Student(
            id=data.get('id', ''),
            name=data.get('name'),
            email=data.get('email'),
            metadata=data.get('metadata', {})
        )
    
    def to_dict(self) -> dict:
        """Convert Student to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'metadata': self.metadata
        }


@dataclass
class Course:
    """LMS-agnostic course representation"""
    id: str
    name: Optional[str] = None
    description: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @staticmethod
    def from_dict(data: dict) -> 'Course':
        """Create Course from dictionary"""
        return Course(
            id=data.get('id', ''),
            name=data.get('name'),
            description=data.get('description'),
            metadata=data.get('metadata', {})
        )
    
    def to_dict(self) -> dict:
        """Convert Course to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'metadata': self.metadata
        }


@dataclass
class Coursework:
    """LMS-agnostic coursework/assignment representation"""
    id: str
    course_id: str
    title: str
    description: Optional[str] = None
    max_points: Optional[float] = None
    due_date: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: Optional[str] = None
    
    @staticmethod
    def from_dict(data: dict) -> 'Coursework':
        """Create Coursework from dictionary"""
        return Coursework(
            id=data.get('id', ''),
            course_id=data.get('course_id', ''),
            title=data.get('title', ''),
            description=data.get('description'),
            max_points=data.get('max_points'),
            due_date=data.get('due_date'),
            metadata=data.get('metadata', {}),
            created_at=data.get('creationTime'),
        )
    
    def to_dict(self) -> dict:
        """Convert Coursework to dictionary"""
        return {
            'id': self.id,
            'course_id': self.course_id,
            'title': self.title,
            'description': self.description,
            'max_points': self.max_points,
            'due_date': self.due_date,
            'metadata': self.metadata
        }


@dataclass
class Submission:
    """LMS-agnostic submission representation"""
    id: str
    course_id: str
    coursework_id: str
    student_id: str
    state: str  # NEW, TURNED_IN, etc.
    submitted_at: Optional[str] = None
    attachments: List[str] = field(default_factory=list)  # File paths/URLs
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @staticmethod
    def from_dict(data: dict) -> 'Submission':
        """Create Submission from dictionary"""
        return Submission(
            id=data.get('id', ''),
            course_id=data.get('course_id', ''),
            coursework_id=data.get('coursework_id', ''),
            student_id=data.get('student_id', ''),
            state=data.get('state', 'NEW'),
            submitted_at=data.get('submitted_at'),
            attachments=data.get('attachments', []),
            metadata=data.get('metadata', {})
        )
    
    def to_dict(self) -> dict:
        """Convert Submission to dictionary"""
        return {
            'id': self.id,
            'course_id': self.course_id,
            'coursework_id': self.coursework_id,
            'student_id': self.student_id,
            'state': self.state,
            'submitted_at': self.submitted_at,
            'attachments': self.attachments,
            'metadata': self.metadata
        }


