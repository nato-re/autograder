"""
Google Classroom service integration.
"""

import os
from typing import Optional, List, Dict, Any
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from .auth import GoogleAuthenticator
from ...models import Course, Coursework, Student, Submission
from ...utils.logger import get_logger

logger = get_logger(__name__)


class ClassroomService:
    """
    Service for interacting with Google Classroom API.
    
    Uses internal data models from .models.
    """
    
    def __init__(self, token_path: str = 'token.json', credentials_path: str = 'credentials.json'):
        """
        Initialize Classroom service.
        
        Args:
            token_path: Path to token.json file
            credentials_path: Path to credentials.json file
        """
        authenticator = GoogleAuthenticator(token_path, credentials_path)
        creds = authenticator.authenticate()
        if not creds:
            raise ValueError("Failed to authenticate with Google Classroom API")
        
        self.service = build('classroom', 'v1', credentials=creds)
        self.drive_service = build('drive', 'v3', credentials=creds)
        self.temp_dir = os.path.join(os.curdir, 'tmp', 'assignment_grading')
        os.makedirs(self.temp_dir, exist_ok=True)
        self.logger = get_logger(__name__)
    
    def get_course(self, course_id: str) -> Course:
        """Get a specific course by ID."""
        course = self.service.courses().get(id=course_id).execute()
        return self._parse_course(course)
    
    def get_courses(self, course_name_filter: Optional[str] = None, course_name_exception_filter: Optional[str] = None) -> List[Course]:
        """Get all courses, optionally filtered by name."""
        results = self.service.courses().list().execute()
        courses = results.get('courses', [])
        courses_parsed = [self._parse_course(c) for c in courses]
        
        if course_name_filter:
            courses_parsed = [
                c for c in courses_parsed
                if c.name and course_name_filter.upper() in c.name.upper() and (not course_name_exception_filter or course_name_exception_filter.upper() not in c.name.upper())
            ]
        
        return courses_parsed
    
    def get_coursework(self, course_id: str, coursework_id: str) -> Coursework:
        """Get a specific coursework by ID."""
        coursework = self.service.courses().courseWork().get(
            courseId=course_id,
            id=coursework_id,
        ).execute()
        return self._parse_coursework(coursework, course_id)
    
    def get_all_courseworks(self, course_id: str) -> List[Coursework]:
        """Get all courseworks for a course."""
        try:
            courseworks = self.service.courses().courseWork().list(courseId=course_id).execute()
            result = []
            for cw_data in courseworks.get('courseWork', []):
                coursework = self._parse_coursework(cw_data, course_id)
                result.append(coursework)
            return result
        except Exception as e:
            self.logger.error(f"Error getting courseworks for course {course_id}: {e}")
            return []
    
    def get_coursework_submissions(self, course_id: str, coursework_id: str) -> List[Submission]:
        """Get all submissions for a coursework."""
        try:
            submissions = self.service.courses().courseWork().studentSubmissions().list(
                courseId=course_id,
                courseWorkId=coursework_id,
                states=[]
            ).execute()
            
            result = []
            for sub_data in submissions.get('studentSubmissions', []):
                submission = self._parse_submission(sub_data, course_id, coursework_id)
                result.append(submission)
            return result
        except Exception as e:
            self.logger.error(f"Error getting submissions: {e}")
            raise
    
    def get_coursework_submission(self, course_id: str, coursework_id: str, submission_id: str) -> Submission:
        """Get a specific submission by ID."""
        try:
            submission = self.service.courses().courseWork().studentSubmissions().get(
                courseId=course_id,
                courseWorkId=coursework_id,
                id=submission_id
            ).execute()
            return self._parse_submission(submission, course_id, coursework_id)
        except Exception as e:
            self.logger.error(f"Error getting submission: {e}")
            raise
    
    def get_student_name(self, user_id: str) -> str:
        """Get student name from user profile."""
        try:
            profile = self.service.userProfiles().get(userId=user_id).execute()
            name = profile.get('name', {})
            return name.get('fullName', f"Student_{user_id}")
        except Exception:
            return f"Student_{user_id}"
    
    def download_assignment_attachment(self, course_id: str, coursework_id: str, submission_id: str) -> str:
        """Download the student's assignment attachment from Google Classroom."""
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Get raw submission data from API
        submission_data = self.service.courses().courseWork().studentSubmissions().get(
            courseId=course_id,
            courseWorkId=coursework_id,
            id=submission_id
        ).execute()
        
        # Check for attachments
        if 'assignmentSubmission' not in submission_data:
            raise Exception("No assignment submission found")
        
        assignment_sub = submission_data['assignmentSubmission']
        attachments = assignment_sub.get('attachments', [])
        
        if not attachments:
            raise Exception("No attachments found in submission")
        
        # Download all attachments
        for attachment in attachments:
            drive_file = attachment.get('driveFile')
            
            if drive_file:
                file_id = drive_file.get('id')
                
                if file_id:
                    request = self.drive_service.files().get_media(fileId=file_id)
                    file_name = drive_file.get('title', f"submission_{submission_id}")
                    
                    temp_file_path = os.path.join(self.temp_dir, submission_id, file_name)
                    os.makedirs(os.path.dirname(temp_file_path), exist_ok=True)
                    
                    with open(temp_file_path, 'wb') as f:
                        downloader = MediaIoBaseDownload(f, request)
                        done = False
                        while not done:
                            status, done = downloader.next_chunk()
                            self.logger.info(f"Download {int(status.progress() * 100)}%.")
        
        return os.path.join(self.temp_dir, submission_id)
    
    def get_coursework_max_points(self, course_id: str, coursework_id: str) -> float:
        """Get the maximum points for a coursework assignment."""
        try:
            coursework = self.service.courses().courseWork().get(
                courseId=course_id,
                id=coursework_id
            ).execute()
            return float(coursework.get('maxPoints', 100))
        except Exception as e:
            self.logger.error(f"Error getting coursework details: {e}")
            return 100.0
    
    def update_grade(self, course_id: str, coursework_id: str, submission_id: str,
                    grade_data: Optional[Dict[str, Any]] = None, scaled_score: Optional[float] = None) -> Dict[str, Any]:
        """Update the student's grade in Google Classroom."""
        if scaled_score is None:
            if grade_data:
                max_points = self.get_coursework_max_points(course_id, coursework_id)
                percentage_score = grade_data.get('score', 0)
                scaled_score = (percentage_score / 100.0) * max_points
            else:
                raise ValueError("Either grade_data or scaled_score must be provided")
        
        try:
            result = self.service.courses().courseWork().studentSubmissions().patch(
                courseId=course_id,
                courseWorkId=coursework_id,
                id=submission_id,
                updateMask='draftGrade',
                body={
                    'draftGrade': scaled_score,
                    'state': 'RETURNED'
                },
            ).execute()
            
            return result
        except Exception as e:
            self.logger.error(f"Error updating grade: {e}")
            raise
    
    def _parse_course(self, course_data: Dict[str, Any]) -> Course:
        """Parse Google Classroom course data to internal Course model."""
        return Course(
            id=course_data.get('id', ''),
            name=course_data.get('name'),
            description=course_data.get('description'),
            metadata={
                'section': course_data.get('section'),
                'room': course_data.get('room'),
                'ownerId': course_data.get('ownerId'),
                'creationTime': course_data.get('creationTime'),
                'updateTime': course_data.get('updateTime'),
            }
        )
    
    def _parse_coursework(self, coursework_data: Dict[str, Any], course_id: str) -> Coursework:
        """Parse Google Classroom coursework data to internal Coursework model."""
        due_date = None
        if 'dueDate' in coursework_data:
            dd = coursework_data['dueDate']
            due_date = f"{dd.get('year')}-{dd.get('month')}-{dd.get('day')}"
        if 'creationTime' in coursework_data:
            ct = coursework_data['creationTime']
            # '2025-11-05T14:30:15.368Z'
            created_at = ct.split('T')[0]
            
        
        return Coursework(
            id=coursework_data.get('id', ''),
            course_id=course_id,
            title=coursework_data.get('title', ''),
            description=coursework_data.get('description'),
            max_points=float(coursework_data.get('maxPoints', 0)) if coursework_data.get('maxPoints') else None,
            due_date=due_date,
            metadata={
                'state': coursework_data.get('state'),
                'creationTime': coursework_data.get('creationTime'),
                'updateTime': coursework_data.get('updateTime'),
                'workType': coursework_data.get('workType'),
            },
            created_at=created_at,
        )
    
    def _parse_submission(self, submission_data: Dict[str, Any], course_id: str, coursework_id: str) -> Submission:
        """Parse Google Classroom submission data to internal Submission model."""
        attachments = []
        if 'assignmentSubmission' in submission_data:
            assignment_sub = submission_data['assignmentSubmission']
            if 'attachments' in assignment_sub:
                attachments = assignment_sub['attachments']
        
        # Extract file paths/URLs from attachments for the attachments list
        attachment_paths = []
        for att in attachments:
            if 'driveFile' in att:
                attachment_paths.append(att['driveFile'].get('id', ''))
            elif 'link' in att:
                attachment_paths.append(att['link'].get('url', ''))
        
        return Submission(
            id=submission_data.get('id', ''),
            course_id=course_id,
            coursework_id=coursework_id,
            student_id=submission_data.get('userId', ''),
            state=submission_data.get('state', 'NEW'),
            submitted_at=submission_data.get('updateTime') or submission_data.get('creationTime'),
            attachments=attachment_paths,
            metadata={
                'attachments': attachments,  # Full attachment data for download
                'draftGrade': submission_data.get('draftGrade'),
                'assignedGrade': submission_data.get('assignedGrade'),
                'late': submission_data.get('late', False),
            }
        )

