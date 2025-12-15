"""
CSV report writer for grading results.
"""

import csv
import os
from pathlib import Path
from typing import Dict, Any, List

from ..models import RequirementGrade


class CSVReport:
    """Handles writing grading results to CSV file"""
    
    def __init__(self, report_path: str = 'reports/autograder_grading.csv'):
        """
        Initialize CSV report.
        
        Args:
            report_path: Path to the CSV report file
        """
        self.report_path = report_path
        self._ensure_report_directory()
        self._file_exists = os.path.exists(self.report_path)
    
    def _ensure_report_directory(self):
        """Create reports directory if it doesn't exist"""
        report_dir = os.path.dirname(self.report_path)
        if report_dir:
            Path(report_dir).mkdir(parents=True, exist_ok=True)
    
    def write_result(
        self,
        student_name: str,
        course_name: str,
        coursework_name: str,
        grade: float,
        grade_explanation: str,
        requirement_grades: List[RequirementGrade]
    ):
        """
        Write a single grading result to the CSV file.
        
        Args:
            student_name: Full name of the student
            course_name: Name of the course
            coursework_name: Title of the coursework
            grade: Final grade (sum of requirement grades)
            grade_explanation: Combined explanations from all requirements
        """
        row = {
            'student_name': student_name,
            'course_name': course_name,
            'coursework_name': coursework_name,
            'grade': grade,
            'grade_explanation': grade_explanation
        }
        for req_grade in requirement_grades:
            row[f'requirement_{req_grade.requirement}'] = req_grade.grade
        
        file_exists = os.path.exists(self.report_path)
        with open(self.report_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(
                f,
                fieldnames=['student_name', 'course_name', 'coursework_name', 'grade', 'grade_explanation'] + [f'requirement_{req_grade.requirement}' for req_grade in requirement_grades]
            )
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow(row)
    
    def is_submission_processed(self, student_name: str, course_name: str, coursework_name: str) -> bool:
        """
        Check if a submission has already been processed.
        
        Args:
            student_name: Full name of the student
            course_name: Name of the course
            coursework_name: Title of the coursework
        
        Returns:
            True if submission is already in the report, False otherwise
        """
        if not os.path.exists(self.report_path):
            return False
        
        try:
            with open(self.report_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if (row.get('student_name', '').strip() == student_name.strip() and
                        row.get('course_name', '').strip() == course_name.strip() and
                        row.get('coursework_name', '').strip() == coursework_name.strip()):
                        return True
            return False
        except Exception as e:
            print(f"Warning: Error checking if submission is processed: {e}")
            return False

