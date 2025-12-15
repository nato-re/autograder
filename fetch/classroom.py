"""
Google Classroom fetch strategy implementation.
"""

import os
import shutil
from typing import Optional
from .base import FetchStrategy
from ..models import FetchRequest, FetchResult, ExtractedSubmission
from ..utils.errors import FetchError
from ..utils.logger import get_logger
from ..integrations.google import ClassroomService
from ..integrations import unzip_file, sanitize_filename

logger = get_logger(__name__)


class ClassroomFetchStrategy(FetchStrategy):
    """
    Fetch strategy for Google Classroom.
    
    Downloads submissions from Google Classroom and extracts archive files.
    """
    
    def __init__(self, temp_dir: Optional[str] = None):
        """
        Initialize Classroom fetch strategy.
        
        Args:
            temp_dir: Temporary directory for downloads (default: ./tmp/autograder)
        """
        self.service = ClassroomService()
        self.temp_dir = temp_dir or os.path.join(os.curdir, 'tmp', 'autograder')
        os.makedirs(self.temp_dir, exist_ok=True)
        self.logger = get_logger(__name__)
    
    def fetch(self, request: FetchRequest) -> FetchResult:
        """
        Fetch and extract a submission from Google Classroom.
        
        Args:
            request: FetchRequest with submission, course, coursework, and student info
        
        Returns:
            FetchResult with extracted submission data
        
        Raises:
            FetchError if fetching fails
        """
        try:
            submission = request.submission
            course = request.course
            coursework = request.coursework
            student = request.student
            
            self.logger.info(
                f"Fetching submission {submission.id} for student {student.name} "
                f"from course {course.name}"
            )
            
            # Download submission using existing ClassroomService
            temp_path = self.service.download_assignment_attachment(
                submission.course_id,
                submission.coursework_id,
                submission.id
            )
            
            # Find archive file in temp path
            archive_file = None
            archive_extensions = ('.zip', '.rar', '.7z', '.tar', '.tar.gz', 
                                 '.tar.bz2', '.tar.xz')
            
            if os.path.exists(temp_path):
                for file_path in os.listdir(temp_path):
                    full_path = os.path.join(temp_path, file_path)
                    if os.path.isfile(full_path) and file_path.lower().endswith(archive_extensions):
                        archive_file = full_path
                        break
            
            if not archive_file:
                raise FetchError("No archive file found in submission")
            
            self.logger.info(f"Found archive file: {archive_file}")
            
            # Extract submission
            extract_to = os.path.join(
                self.temp_dir,
                sanitize_filename(course.name or "course"),
                sanitize_filename(coursework.title),
                sanitize_filename(student.name or "student"),
                submission.id
            )
            
            self.logger.info(f"Extracting to: {extract_to}")
            
            # Use internal unzip_file function
            unzip_file(archive_file, extract_to)
            
            # Copy archive file to extracted directory before cleanup
            # This ensures it's available for evaluation step
            archive_filename = os.path.basename(archive_file)
            persistent_archive_path = os.path.join(extract_to, archive_filename)
            if not os.path.exists(persistent_archive_path):
                shutil.copy2(archive_file, persistent_archive_path)
                self.logger.info(f"Copied archive to persistent location: {persistent_archive_path}")
            
            # List extracted files
            extracted_files = []
            if os.path.exists(extract_to):
                for root, dirs, files in os.walk(extract_to):
                    for file in files:
                        file_path = os.path.join(root, file)
                        rel_path = os.path.relpath(file_path, extract_to)
                        extracted_files.append(rel_path)
            
            # Create ExtractedSubmission with persistent archive path
            extracted_submission = ExtractedSubmission(
                submission=submission,
                extracted_dir=extract_to,
                archive_path=persistent_archive_path,  # Use persistent path instead of temp path
                files=extracted_files
            )
            
            # Cleanup temp download directory
            try:
                if os.path.exists(temp_path):
                    shutil.rmtree(temp_path)
            except Exception as e:
                self.logger.warning(f"Could not clean up temp directory {temp_path}: {e}")
            
            self.logger.info(
                f"Successfully extracted {len(extracted_files)} files from submission {submission.id}"
            )
            
            return FetchResult(
                extracted_submission=extracted_submission,
                success=True
            )
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error fetching submission {request.submission.id}: {error_msg}")
            return FetchResult(
                extracted_submission=ExtractedSubmission(
                    submission=request.submission,
                    extracted_dir="",
                    archive_path=None,
                    files=[]
                ),
                success=False,
                error=error_msg
            )


