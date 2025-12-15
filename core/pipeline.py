"""
Grading pipeline orchestrator.

Coordinates the three main steps: Fetch, Evaluate, and Grade.
"""

import time
from typing import Optional
from ..models import (
    Submission, Course, Coursework, Student,
    FetchRequest, FetchResult,
    EvaluationRequest, EvaluationResult,
    GradeRequest, GradeResult,
    PipelineResult, PipelineError, ProcessingStatus
)
from ..fetch import FetchStrategy
from ..evaluate import EvaluateStrategy
from ..grade import GradeStrategy
from ..utils.errors import FetchError, EvaluateError, GradeError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class GradingPipeline:
    """
    Main pipeline orchestrator for the grading process.
    
    Coordinates three steps:
    1. Fetch: Download and extract submission
    2. Evaluate: Process files and evaluate with AI
    3. Grade: Calculate and persist grades
    """
    
    def __init__(
        self,
        fetch_strategy: FetchStrategy,
        evaluate_strategy: EvaluateStrategy,
        grade_strategy: GradeStrategy
    ):
        """
        Initialize the grading pipeline.
        
        Args:
            fetch_strategy: Strategy for fetching submissions
            evaluate_strategy: Strategy for evaluating submissions
            grade_strategy: Strategy for grading and persisting results
        """
        self.fetch_strategy = fetch_strategy
        self.evaluate_strategy = evaluate_strategy
        self.grade_strategy = grade_strategy
        self.logger = get_logger(__name__)
    
    def process(
        self,
        submission: Submission,
        course: Course,
        coursework: Coursework,
        student: Student
    ) -> PipelineResult:
        """
        Process a single submission through the complete pipeline.
        
        Args:
            submission: Submission to process
            course: Course information
            coursework: Coursework information
            student: Student information
        
        Returns:
            PipelineResult with complete processing information
        """
        start_time = time.time()
        result = PipelineResult(
            submission=submission,
            status=ProcessingStatus.NEW
        )
        
        try:
            # Step 1: Fetch
            self.logger.info(f"Fetching submission {submission.id} for student {student.name}")
            fetch_request = FetchRequest(
                submission=submission,
                course=course,
                coursework=coursework,
                student=student
            )
            
            try:
                fetch_result = self.fetch_strategy.fetch(fetch_request)
                result.fetch_result = fetch_result
                result.status = ProcessingStatus.FETCHED
                
                if not fetch_result.success:
                    raise FetchError(fetch_result.error or "Fetch failed")
                
                self.logger.info(f"Successfully fetched submission {submission.id}")
                
            except Exception as e:
                error = PipelineError(
                    step="fetch",
                    error_type=type(e).__name__,
                    message=str(e),
                    details={"exception": repr(e)}
                )
                result.error = error
                result.status = ProcessingStatus.ERROR
                self.logger.error(f"Error fetching submission {submission.id}: {e}")
                return result
            
            # Step 2: Evaluate
            if result.fetch_result and result.fetch_result.success:
                self.logger.info(f"Evaluating submission {submission.id}")
                evaluation_request = EvaluationRequest(
                    extracted_submission=result.fetch_result.extracted_submission,
                    requirements=coursework.description or "",
                    prompt_template=None  # Will be handled by evaluate strategy
                )
                
                try:
                    evaluation_result = self.evaluate_strategy.evaluate(evaluation_request)
                    result.evaluation_result = evaluation_result
                    result.status = ProcessingStatus.EVALUATED
                    
                    if not evaluation_result.success:
                        raise EvaluateError(evaluation_result.error or "Evaluation failed")
                    
                    self.logger.info(
                        f"Successfully evaluated submission {submission.id}: "
                        f"grade {evaluation_result.total_grade}"
                    )
                    
                except Exception as e:
                    error = PipelineError(
                        step="evaluate",
                        error_type=type(e).__name__,
                        message=str(e),
                        details={"exception": repr(e)}
                    )
                    result.error = error
                    result.status = ProcessingStatus.ERROR
                    self.logger.error(f"Error evaluating submission {submission.id}: {e}")
                    return result
            
            # Step 3: Grade
            if result.evaluation_result and result.evaluation_result.success:
                self.logger.info(f"Grading submission {submission.id}")
                grade_request = GradeRequest(
                    evaluation_result=result.evaluation_result,
                    coursework=coursework,
                    submission=submission,
                    student=student,
                    course=course
                )
                
                try:
                    grade_result = self.grade_strategy.grade(grade_request)
                    result.grade_result = grade_result
                    result.status = ProcessingStatus.GRADED
                    
                    if not grade_result.success:
                        raise GradeError(grade_result.error or "Grade failed")
                    
                    self.logger.info(
                        f"Successfully graded submission {submission.id}: "
                        f"final grade {grade_result.final_grade.scaled_grade}/{grade_result.final_grade.max_points}"
                    )
                    
                except Exception as e:
                    error = PipelineError(
                        step="grade",
                        error_type=type(e).__name__,
                        message=str(e),
                        details={"exception": repr(e)}
                    )
                    result.error = error
                    result.status = ProcessingStatus.ERROR
                    self.logger.error(f"Error grading submission {submission.id}: {e}")
                    return result
        
        except Exception as e:
            # Unexpected error
            error = PipelineError(
                step="pipeline",
                error_type=type(e).__name__,
                message=str(e),
                details={"exception": repr(e)}
            )
            result.error = error
            result.status = ProcessingStatus.ERROR
            self.logger.error(f"Unexpected error processing submission {submission.id}: {e}")
        
        finally:
            result.processing_time = time.time() - start_time
            self.logger.info(
                f"Completed processing submission {submission.id} in "
                f"{result.processing_time:.2f} seconds (status: {result.status.value})"
            )
        
        return result

