"""
SQLite grade strategy implementation.
"""

import sqlite3
import os
from typing import Optional
from .base import GradeStrategy
from ..models import GradeRequest, GradeResult
from ..utils.errors import GradeError
from ..utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)


class SQLiteGradeStrategy(GradeStrategy):
    """
    Grade strategy that persists grades to SQLite database.
    """
    
    def __init__(self, db_path: str = 'database.sqlite'):
        """
        Initialize SQLite grade strategy.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.logger = get_logger(__name__)
        self._ensure_database()
    
    def _ensure_database(self):
        """Create database and table if they don't exist"""
        os.makedirs(os.path.dirname(self.db_path) if os.path.dirname(self.db_path) else '.', exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                submission_id TEXT NOT NULL,
                course_id TEXT NOT NULL,
                coursework_id TEXT NOT NULL,
                student_id TEXT NOT NULL,
                student_name TEXT,
                course_name TEXT,
                coursework_name TEXT,
                raw_grade REAL NOT NULL,
                scaled_grade REAL NOT NULL,
                max_points REAL NOT NULL,
                percentage REAL NOT NULL,
                grade_explanation TEXT,
                summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(submission_id, coursework_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def grade(self, request: GradeRequest) -> GradeResult:
        """
        Calculate and persist grade to SQLite.
        
        Args:
            request: GradeRequest with evaluation result, coursework, and submission
        
        Returns:
            GradeResult with final grade and persistence information
        """
        try:
            evaluation_result = request.evaluation_result
            coursework = request.coursework
            submission = request.submission
            student = request.student
            course = request.course
            
            # Calculate final grade
            max_points = coursework.max_points or 100.0
            final_grade = self.calculate_final_grade(
                total_grade=evaluation_result.total_grade,
                max_points=max_points
            )
            
            # Get student name from student object (from profile search)
            student_name = student.name or f"Student_{student.id}"
            # Get course name from course object
            course_name = course.name or f"Course_{course.id}"
            
            # Build grade explanation
            explanations = []
            for req_grade in evaluation_result.requirement_grades:
                explanations.append(
                    f"{req_grade.requirement}: {req_grade.explanation} (Grade: {req_grade.grade})"
                )
            grade_explanation = "\n".join(explanations)
            
            # Insert into database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO grades (
                    submission_id, course_id, coursework_id, student_id,
                    student_name, course_name, coursework_name,
                    raw_grade, scaled_grade, max_points, percentage,
                    grade_explanation, summary
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                submission.id,
                submission.course_id,
                submission.coursework_id,
                submission.student_id,
                student_name,
                course_name,
                coursework.title,
                final_grade.raw_grade,
                final_grade.scaled_grade,
                final_grade.max_points,
                final_grade.percentage,
                grade_explanation,
                evaluation_result.summary
            ))
            
            conn.commit()
            conn.close()
            
            self.logger.info(
                f"Successfully persisted grade to SQLite: {final_grade.scaled_grade}/{final_grade.max_points}"
            )
            
            return GradeResult(
                final_grade=final_grade,
                persisted_to=['sqlite'],
                success=True
            )
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error persisting grade to SQLite: {error_msg}")
            return GradeResult(
                final_grade=self.calculate_final_grade(0.0, request.coursework.max_points or 100.0),
                persisted_to=[],
                success=False,
                error=error_msg
            )


