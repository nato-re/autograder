"""
FastAPI application for the autograder system.
"""

import os
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .schemas import (
    GradeRequestSchema,
    GradeResponseSchema,
    BatchGradeRequestSchema,
    BatchGradeResponseSchema,
    BatchGradeByCourseFilterRequestSchema,
    BatchGradeByCourseFilterResponseSchema,
    HealthResponseSchema
)
from .runner import GradingRunner
from ..config import ConfigLoader
from ..models import ProcessingStatus
from ..models.submission import Student
from ..utils.errors import ConfigurationError
from ..utils.logger import get_logger

logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Autograder API",
    description="A flexible, extensible autograder that supports multiple LLMs, LMSs, and storage backends",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global runner instance (can be configured per request or globally)
_global_runner: Optional[GradingRunner] = None


def get_runner(config_path: Optional[str] = None, config_data: Optional[Dict[str, Any]] = None) -> GradingRunner:
    """
    Get or create a GradingRunner instance.
    
    Args:
        config_path: Path to config file
        config_data: Config data as dict
    
    Returns:
        GradingRunner instance
    """
    global _global_runner
    
    if config_path or config_data:
        # Create new runner with specific config
        if config_path:
            return GradingRunner(config_path)
        elif config_data:
            config = ConfigLoader.from_dict(config_data)
            return GradingRunner(config)
    
    # Use global runner or default config
    if _global_runner is None:
        # Try to load from environment or use default
        default_config_path = os.getenv("AUTOGRADER_CONFIG", "configs/laravel_gemini_classroom.json")
        
        # Resolve path relative to package directory if not absolute
        if not os.path.isabs(default_config_path):
            # Get the package directory (refactor_autograder)
            package_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            default_config_path = os.path.join(package_dir, default_config_path)
        
        if os.path.exists(default_config_path):
            _global_runner = GradingRunner(default_config_path)
        else:
            raise ConfigurationError(
                f"No configuration provided and default config not found at: {default_config_path}. "
                "Set AUTOGRADER_CONFIG environment variable or provide config_path/config_data."
            )
    
    return _global_runner


@app.get("/", response_model=HealthResponseSchema)
async def root():
    """Root endpoint - health check"""
    from .. import __version__
    return HealthResponseSchema(
        status="healthy",
        version=__version__
    )


@app.get("/health", response_model=HealthResponseSchema)
async def health():
    """Health check endpoint"""
    from .. import __version__
    return HealthResponseSchema(
        status="healthy",
        version=__version__
    )


@app.post("/grade", response_model=GradeResponseSchema)
async def grade_submission(request: GradeRequestSchema):
    """
    Grade a single submission.
    
    Args:
        request: Grade request with submission, course, coursework, student, and optional config
    
    Returns:
        Grade response with result or error
    """
    try:
        # Get runner
        runner = get_runner(
            config_path=request.config_path,
            config_data=request.config_data
        )
        
        # Convert schemas to models
        submission = request.submission.to_model()
        course = request.course.to_model()
        coursework = request.coursework.to_model()
        student = request.student.to_model()
        
        # Grade submission
        logger.info(f"Grading submission {submission.id} via API")
        result = runner.grade(submission, course, coursework, student)
        
        # Build response
        response_data = {
            "success": result.status == ProcessingStatus.GRADED,
            "status": result.status.value,
            "submission_id": submission.id,
            "processing_time": result.processing_time,
            "result": result.to_dict()
        }
        
        # Add grade information if available
        if result.grade_result and result.grade_result.final_grade:
            response_data["grade"] = result.grade_result.final_grade.scaled_grade
            response_data["max_points"] = result.grade_result.final_grade.max_points
        
        # Add error if present
        if result.error:
            from .schemas import PipelineErrorSchema
            response_data["error"] = PipelineErrorSchema(
                step=result.error.step,
                error_type=result.error.error_type,
                message=result.error.message,
                details=result.error.details
            )
        
        return GradeResponseSchema(**response_data)
        
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error grading submission: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/grade/batch", response_model=BatchGradeResponseSchema)
async def grade_batch(request: BatchGradeRequestSchema, background_tasks: BackgroundTasks):
    """
    Grade multiple submissions in batch.
    
    Args:
        request: Batch grade request with list of items
        background_tasks: FastAPI background tasks (for async processing if needed)
    
    Returns:
        Batch grade response with results
    """
    try:
        # Get runner
        runner = get_runner(
            config_path=request.config_path,
            config_data=request.config_data
        )
        
        results = []
        successful = 0
        failed = 0
        
        # Process each item
        for item in request.items:
            try:
                # Convert schemas to models
                submission = item.submission.to_model()
                course = item.course.to_model()
                coursework = item.coursework.to_model()
                student = item.student.to_model()
                
                # Grade submission
                logger.info(f"Grading submission {submission.id} in batch")
                result = runner.grade(submission, course, coursework, student)
                
                # Build response item
                response_item = {
                    "success": result.status == ProcessingStatus.GRADED,
                    "status": result.status.value,
                    "submission_id": submission.id,
                    "processing_time": result.processing_time,
                    "result": result.to_dict()
                }
                
                # Add grade information if available
                if result.grade_result and result.grade_result.final_grade:
                    response_item["grade"] = result.grade_result.final_grade.scaled_grade
                    response_item["max_points"] = result.grade_result.final_grade.max_points
                
                # Add error if present
                if result.error:
                    from .schemas import PipelineErrorSchema
                    response_item["error"] = PipelineErrorSchema(
                        step=result.error.step,
                        error_type=result.error.error_type,
                        message=result.error.message,
                        details=result.error.details
                    )
                
                results.append(GradeResponseSchema(**response_item))
                
                if result.status == ProcessingStatus.GRADED:
                    successful += 1
                else:
                    failed += 1
                    
            except Exception as e:
                logger.error(f"Error grading submission {item.submission.id} in batch: {e}")
                failed += 1
                results.append(GradeResponseSchema(
                    success=False,
                    status="ERROR",
                    submission_id=item.submission.id,
                    error=PipelineErrorSchema(
                        step="batch",
                        error_type=type(e).__name__,
                        message=str(e),
                        details={}
                    )
                ))
        
        return BatchGradeResponseSchema(
            success=failed == 0,
            total=len(request.items),
            successful=successful,
            failed=failed,
            results=results
        )
        
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in batch grading: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/grade/by-course-filter", response_model=BatchGradeByCourseFilterResponseSchema)
async def grade_by_course_filter(request: BatchGradeByCourseFilterRequestSchema):
    """
    Grade all courseworks from courses matching a filter, optionally filtered by date range.
    
    This endpoint:
    1. Finds all courses matching the course_name_filter
    2. Gets all courseworks (optionally filtered by date range)
    3. Gets all submissions for each coursework
    4. Grades each submission using the configured strategy
    
    Args:
        request: Request with course filter, date range, and optional config
    
    Returns:
        Response with grading summary and results
    """
    try:
        from datetime import datetime
        from ..integrations.google import ClassroomService
        
        # Get runner
        runner = get_runner(
            config_path=request.config_path,
            config_data=request.config_data
        )
        
        # Initialize Classroom service
        classroom_service = ClassroomService()
        
        # Parse date range if provided
        start_date = None
        end_date = None
        if request.start_date:
            try:
                start_date = datetime.strptime(request.start_date, "%Y-%m-%d").date()
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid start_date format. Use YYYY-MM-DD")
        
        if request.end_date:
            try:
                end_date = datetime.strptime(request.end_date, "%Y-%m-%d").date()
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid end_date format. Use YYYY-MM-DD")
        
        # Get courses matching filter
        logger.info(f"Finding courses matching filter: {request.course_name_filter}")
        courses = classroom_service.get_courses(course_name_filter=request.course_name_filter)
        logger.info(f"Found {len(courses)} courses matching '{request.course_name_filter}'")
        
        if not courses:
            return BatchGradeByCourseFilterResponseSchema(
                success=False,
                course_name_filter=request.course_name_filter,
                courses_found=0,
                courseworks_found=0,
                total_submissions=0,
                successful=0,
                failed=0,
                summary={"message": f"No courses found matching '{request.course_name_filter}'"}
            )
        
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
                    if cw.due_date:
                        try:
                            cw_date = datetime.strptime(cw.due_date, "%Y-%m-%d").date()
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
                    if request.submission_states:
                        submissions = [s for s in submissions if s.state in request.submission_states]
                    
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
                                logger.info(
                                    f"    ✓ Graded submission {submission.id}: "
                                    f"{result.grade_result.final_grade.scaled_grade if result.grade_result and result.grade_result.final_grade else 'N/A'}"
                                )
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
        
        # Build summary
        summary = {
            "courses_found": len(courses),
            "courseworks_found": total_courseworks,
            "total_submissions": total_submissions,
            "successful": total_successful,
            "failed": total_failed,
            "success_rate": (total_successful / total_submissions * 100) if total_submissions > 0 else 0
        }
        
        return BatchGradeByCourseFilterResponseSchema(
            success=total_failed == 0,
            course_name_filter=request.course_name_filter,
            courses_found=len(courses),
            courseworks_found=total_courseworks,
            total_submissions=total_submissions,
            successful=total_successful,
            failed=total_failed,
            courses_processed=courses_processed,
            summary=summary
        )
        
    except HTTPException:
        raise
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in batch grading by course filter: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )

