"""
Script to grade submissions using configuration from the 'data' variable.

Edit the 'data' dictionary below to configure grading parameters, then run:
    python scripts/grade_from_json.py

This script uses the same internal logic as the /grade/by-course-filter API endpoint.
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Add the parent of package directory to sys.path to allow package imports
# This makes the script self-contained - it dynamically finds the package parent
script_dir = Path(__file__).parent
package_dir = script_dir.parent  # refactor_autograder/
package_parent = package_dir.parent  # Parent directory containing the package
sys.path.insert(0, str(package_parent))

# Get package name from directory name for dynamic imports
package_name = package_dir.name  # 'refactor_autograder'

# Now we can use package-prefixed imports (works with relative imports inside package)
from refactor_autograder.api.runner import GradingRunner
from refactor_autograder.config import ConfigLoader
from refactor_autograder.integrations.google import ClassroomService
from refactor_autograder.models import ProcessingStatus
from refactor_autograder.models.submission import Student
from refactor_autograder.utils.errors import ConfigurationError
from refactor_autograder.utils.logger import get_logger

# Configuration - Edit this to change grading parameters
# Using a dict to allow extra fields like 'model' and 'prompt_template' that aren't in the schema
data = {
    "course_name_filter": "3E1",
    "start_date": "2025-11-13",
    "end_date": "2025-11-20",
    "submission_states": ["TURNED_IN"],
    "config_path": "configs/laravel_gemini_classroom.yaml",
    "model": "gemini-2.0-flash",
    "prompt_template": None,
    "course_name_exception_filter": "3D2",
}

def grade_by_course_filter_from_config(config: dict):
    """
    Grade all courseworks from courses matching a filter, using the same logic as the API endpoint.
    
    Args:
        config: Configuration dictionary with:
            - course_name_filter: Filter string to match course names
            - start_date: Optional start date (YYYY-MM-DD)
            - end_date: Optional end date (YYYY-MM-DD)
            - submission_states: Optional list of submission states to filter
            - config_path: Path to grading configuration file
            - model: Optional model name override
            - prompt_template: Optional prompt template path override
    """

    
    logger = get_logger(__name__)
    
    try:
        # Prepare config_data if model or prompt_template are provided
        config_path = config.get("config_path")
        config_data = None
        
        if config.get("model") or config.get("prompt_template"):
            # Load base config and override
            if config_path:
                try:
                    # Resolve path relative to package directory
                    if not os.path.isabs(config_path):
                        config_file = package_dir / config_path
                    else:
                        config_file = Path(config_path)
                    
                    if config_file.exists():
                        if config_path.endswith('.json'):
                            import json
                            with open(config_file, 'r') as f:
                                config_data = json.load(f)
                        elif config_path.endswith(('.yaml', '.yml')):
                            import yaml
                            with open(config_file, 'r') as f:
                                config_data = yaml.safe_load(f)
                        else:
                            # Try to load as Python config
                            config_data = ConfigLoader.from_file(str(config_file)).__dict__
                            config_data = config_data if hasattr(config_data, '__dict__') else {}
                    else:
                        logger.warning(f"Config file not found: {config_file}, using defaults")
                        config_data = {}
                except Exception as e:
                    logger.warning(f"Could not load base config: {e}, using defaults")
                    config_data = {}
            else:
                config_data = {}
            
            # Override model if provided
            if config.get("model"):
                config_data.setdefault("evaluate", {})["model_name"] = config["model"]
            
            # Override prompt template if provided
            if config.get("prompt_template"):
                config_data.setdefault("evaluate", {})["template_path"] = config["prompt_template"]
        
        # Get runner
        if config_data:
            grading_config = ConfigLoader.from_dict(config_data)
            runner = GradingRunner(grading_config)
        elif config_path:
            runner = GradingRunner(config_path)
        else:
            raise ConfigurationError("Either config_path or config_data must be provided")
        
        # Initialize Classroom service
        classroom_service = ClassroomService()
        
        # Parse date range if provided
        start_date = None
        end_date = None
        if config.get("start_date"):
            try:
                start_date = datetime.strptime(config["start_date"], "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Invalid start_date format. Use YYYY-MM-DD")
        
        if config.get("end_date"):
            try:
                end_date = datetime.strptime(config["end_date"], "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Invalid end_date format. Use YYYY-MM-DD")
        
        # Get courses matching filter
        course_name_filter = config.get("course_name_filter")
        course_name_exception_filter = config.get("course_name_exception_filter")
        logger.info(f"Finding courses matching filter: {course_name_filter} (excluding {course_name_exception_filter})")
        courses = classroom_service.get_courses(course_name_filter=course_name_filter, course_name_exception_filter=course_name_exception_filter)
        logger.info(f"Found {len(courses)} courses matching '{course_name_filter}'")
        
        if not courses:
            print(f"❌ No courses found matching '{course_name_filter}'")
            return
        
        # Process each course
        total_submissions = 0
        total_successful = 0
        total_failed = 0
        total_courseworks = 0
        courses_processed = []
        
        for course in courses:
            logger.info(f"Processing course: {course.name} (ID: {course.id})")
            course_data = {
                "course_id": course.id,
                "course_name": course.name,
                "courseworks_processed": 0,
                "submissions_processed": 0,
                "successful": 0,
                "failed": 0
            }
            
            # Get all courseworks for this course
            courseworks = classroom_service.get_all_courseworks(course.id)
            logger.info(f"Found {len(courseworks)} courseworks in course {course.name}")
            
            # Filter by date range if provided
            if start_date or end_date:
                filtered_courseworks = []
                for cw in courseworks:
                    if cw.created_at:
                        try:
                            cw_date = datetime.strptime(cw.created_at, "%Y-%m-%d").date()
                            if start_date and cw_date < start_date:
                                continue
                            if end_date and cw_date > end_date:
                                continue
                            filtered_courseworks.append(cw)
                        except ValueError:
                            # If date parsing fails, include the coursework
                            filtered_courseworks.append(cw)
                    else:
                        # If no due date, include if no start_date filter
                        if not start_date:
                            filtered_courseworks.append(cw)
                courseworks = filtered_courseworks
                logger.info(f"After date filter: {len(courseworks)} courseworks")
            
            total_courseworks += len(courseworks)
            
            # Process each coursework
            for coursework in courseworks:
                logger.info(f"  Processing coursework: {coursework.title} (ID: {coursework.id})")
                
                # Get all submissions for this coursework
                try:
                    submissions = classroom_service.get_coursework_submissions(
                        course.id,
                        coursework.id
                    )
                    
                    # Filter by state if specified
                    submission_states = config.get("submission_states")
                    if submission_states:
                        submissions = [s for s in submissions if s.state in submission_states]
                    
                    logger.info(f"  Found {len(submissions)} submissions")
                    
                    if not submissions:
                        continue
                    
                    # Process each submission
                    for submission in submissions:
                        total_submissions += 1
                        course_data["submissions_processed"] += 1
                        
                        # Get student info
                        try:
                            student_name = classroom_service.get_student_name(submission.student_id)
                            student = Student(
                                id=submission.student_id,
                                name=student_name,
                                email=None
                            )
                        except Exception as e:
                            logger.warning(f"Could not get student name for {submission.student_id}: {e}")
                            student = Student(
                                id=submission.student_id,
                                name=f"Student_{submission.student_id}",
                                email=None
                            )
                        
                        # Grade the submission
                        try:
                            result = runner.grade(submission, course, coursework, student)
                            
                            if result.status == ProcessingStatus.GRADED:
                                total_successful += 1
                                course_data["successful"] += 1
                                grade = result.grade_result.final_grade.scaled_grade if result.grade_result and result.grade_result.final_grade else 'N/A'
                                logger.info(f"    ✓ Graded submission {submission.id}: {grade}")
                            else:
                                total_failed += 1
                                course_data["failed"] += 1
                                error_msg = result.error.message if result.error else "Unknown error"
                                logger.error(f"    ✗ Failed to grade submission {submission.id}: {error_msg}")
                        
                        except Exception as e:
                            total_failed += 1
                            course_data["failed"] += 1
                            logger.error(f"    ✗ Error grading submission {submission.id}: {e}", exc_info=True)
                
                except Exception as e:
                    logger.error(f"  Error getting submissions for {coursework.title}: {e}")
                    continue
            
            course_data["courseworks_processed"] = len(courseworks)
            courses_processed.append(course_data)
        
        # Print summary
        print("\n" + "="*60)
        print("GRADING SUMMARY")
        print("="*60)
        print(f"Course filter: {course_name_filter}")
        print(f"Courses found: {len(courses)}")
        print(f"Courseworks found: {total_courseworks}")
        print(f"Total submissions: {total_submissions}")
        print(f"Successful: {total_successful}")
        print(f"Failed: {total_failed}")
        if total_submissions > 0:
            success_rate = (total_successful / total_submissions * 100)
            print(f"Success rate: {success_rate:.1f}%")
        
        # Per-course breakdown
        if courses_processed:
            print(f"\nPer-course breakdown:")
            for course_info in courses_processed:
                print(f"  {course_info.get('course_name', 'Unknown')}:")
                print(f"    Courseworks: {course_info.get('courseworks_processed', 0)}")
                print(f"    Submissions: {course_info.get('submissions_processed', 0)}")
                print(f"    Successful: {course_info.get('successful', 0)}")
                print(f"    Failed: {course_info.get('failed', 0)}")
        
        print("="*60 + "\n")
        
    except Exception as e:
        logger.error(f"Error in batch grading: {e}", exc_info=True)
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    print("🚀 Starting batch grading from configuration...")
    print(f"📋 Configuration:")
    print(f"   Course filter: {data.get('course_name_filter')}")
    print(f"   Date range: {data.get('start_date')} to {data.get('end_date')}")
    print(f"   Submission states: {data.get('submission_states')}")
    print(f"   Config: {data.get('config_path')}")
    if data.get("model"):
        print(f"   Model override: {data.get('model')}")
    if data.get("prompt_template"):
        print(f"   Prompt template: {data.get('prompt_template')}")
    print()
    
    grade_by_course_filter_from_config(data)
