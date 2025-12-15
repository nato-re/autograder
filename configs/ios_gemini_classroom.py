"""
Example configuration: iOS + Gemini + Classroom

Python class configuration for grading iOS projects using Gemini API
and persisting to both CSV and Google Classroom.
"""

from ..config import GradingConfig
from ..fetch import ClassroomFetchStrategy
from ..evaluate import GeminiEvaluateStrategy
from ..grade import CompositeGradeStrategy, CSVGradeStrategy, ClassroomGradeStrategy
from ..evaluate.components import IOSFileFilterStrategy

# Create configuration
config = GradingConfig(
    name="iOS Gemini Classroom",
    description="Grade iOS projects with Gemini API, persist to CSV and Classroom",
    fetch_strategy=ClassroomFetchStrategy(
        temp_dir='tmp/autograder'
    ),
    evaluate_strategy=GeminiEvaluateStrategy(
        project_type="iOS",
        file_filter=IOSFileFilterStrategy(),
        model_name="gemini-2.0-flash-exp"
    ),
    grade_strategy=CompositeGradeStrategy([
        CSVGradeStrategy(report_path='reports/ios_gemini_grading.csv'),
        ClassroomGradeStrategy()
    ])
)


