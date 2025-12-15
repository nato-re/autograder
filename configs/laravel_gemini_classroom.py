"""
Example configuration: Laravel + Gemini + Classroom

Python class configuration for grading Laravel projects using Gemini API
and persisting to both CSV and Google Classroom.
"""

from ..config import GradingConfig
from ..fetch import ClassroomFetchStrategy
from ..evaluate import GeminiEvaluateStrategy
from ..grade import CompositeGradeStrategy, CSVGradeStrategy, ClassroomGradeStrategy
from ..evaluate.components import LaravelFileFilterStrategy

# Create configuration
config = GradingConfig(
    name="Laravel Gemini Classroom",
    description="Grade Laravel projects with Gemini API, persist to CSV and Classroom",
    fetch_strategy=ClassroomFetchStrategy(
        temp_dir='tmp/autograder'
    ),
    evaluate_strategy=GeminiEvaluateStrategy(
        project_type="Laravel",
        file_filter=LaravelFileFilterStrategy(),
        model_name="gemini-2.0-flash-exp"
    ),
    grade_strategy=CompositeGradeStrategy([
        CSVGradeStrategy(report_path='reports/laravel_gemini_grading.csv'),
        ClassroomGradeStrategy()
    ])
)


