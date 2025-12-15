# Agent Context - Refactor Autograder System

## Project Overview

This is a self-contained, extensible autograder system built from scratch in `src/helpers/refactor_autograder/`. The system supports multiple LLMs (Gemini, OpenAI, Anthropic), multiple LMSs (Google Classroom, Canvas, Custom), and multiple storage backends (CSV, SQLite, Classroom API).

## Architecture

### Core Design: 3-Step Pipeline

The grading process follows a clean 3-step pipeline:

1. **FetchSubmission**: Download and extract student submissions from LMS
2. **EvaluateSubmission**: Process files, extract requirements, build prompts, send to LLM
3. **GradeSubmission**: Calculate grades, scale to max points, persist to storage backends

### Key Principles

- **Self-Contained**: No dependencies on external `helpers` modules
- **Strategy Pattern**: All components use strategy pattern for extensibility
- **LMS-Agnostic**: Data models work with any LMS
- **LLM-Agnostic**: Evaluation strategies work with any LLM
- **Storage-Agnostic**: Grade strategies work with any storage backend
- **Multi-Format Config**: Supports Python classes, JSON, YAML, TOML

## Directory Structure

```
src/helpers/refactor_autograder/
├── __init__.py                 # Main package exports
├── types/                      # Data models (LMS/LLM-agnostic)
│   ├── submission.py           # Student, Course, Coursework, Submission
│   ├── fetch.py                # FetchRequest, ExtractedSubmission, FetchResult
│   ├── evaluate.py             # EvaluationRequest, EvaluationResult, RequirementGrade
│   ├── grade.py                # GradeRequest, GradeResult, FinalGrade
│   └── pipeline.py             # PipelineResult, PipelineError, ProcessingStatus
├── core/                       # Core orchestration
│   └── pipeline.py             # GradingPipeline orchestrator
├── fetch/                      # Fetch strategies (LMS abstraction)
│   ├── base.py                 # FetchStrategy interface
│   ├── classroom.py            # Google Classroom implementation
│   ├── canvas.py               # Canvas placeholder
│   └── custom_lms.py           # Custom LMS implementation
├── evaluate/                   # Evaluate strategies (LLM abstraction)
│   ├── base.py                 # EvaluateStrategy interface
│   ├── gemini.py               # Gemini implementation
│   ├── openai.py               # OpenAI placeholder
│   ├── anthropic.py            # Anthropic placeholder
│   └── components/             # Evaluation components
│       ├── file_filter.py      # File filtering (Laravel, iOS, Generic)
│       ├── requirements_extractor.py  # Requirements extraction
│       └── prompt_builder.py   # Prompt building
├── grade/                      # Grade strategies (Storage abstraction)
│   ├── base.py                 # GradeStrategy interface
│   ├── csv.py                  # CSV storage
│   ├── sqlite.py               # SQLite storage
│   ├── classroom.py            # Google Classroom API
│   └── composite.py            # Multiple backends
├── config/                     # Configuration system
│   ├── base.py                 # GradingConfig class
│   ├── loader.py               # ConfigLoader (Python/JSON/YAML/TOML)
│   └── schema.py               # JSON schema for validation
├── configs/                    # Example configurations
│   ├── laravel_gemini_classroom.py
│   ├── laravel_gemini_classroom.json
│   ├── laravel_gemini_classroom.yaml
│   ├── ios_gemini_classroom.py
│   ├── ios_gemini_classroom.json
│   └── ios_gemini_classroom.yaml
├── api/                        # API integration layer
│   ├── runner.py               # GradingRunner for API usage
│   └── endpoints.py            # Future API endpoint definitions
├── integrations/               # External service integrations
│   ├── file_utils.py           # File operations (unzip, sanitize)
│   ├── csv_report.py           # CSV report writer
│   └── google/                 # Google services
│       ├── auth.py             # Google authentication
│       ├── classroom.py        # Google Classroom service
│       └── gemini.py           # Google Gemini service
└── utils/                      # Utilities
    ├── errors.py               # Custom exceptions
    ├── logger.py               # Logging utilities
    └── validation.py           # Validation utilities
```

## Data Models

All data models are in `types/` and are LMS-agnostic and LLM-agnostic:

### Core Domain Models (`types/submission.py`)
- `Student`: id, name, email, metadata
- `Course`: id, name, description, metadata
- `Coursework`: id, course_id, title, description, max_points, due_date, metadata
- `Submission`: id, course_id, coursework_id, student_id, state, submitted_at, attachments, metadata

### Pipeline Models
- `FetchRequest`, `FetchResult`, `ExtractedSubmission` (fetch step)
- `EvaluationRequest`, `EvaluationResult`, `RequirementGrade`, `LLMResponse` (evaluate step)
- `GradeRequest`, `GradeResult`, `FinalGrade` (grade step)
- `PipelineResult`, `PipelineError`, `ProcessingStatus` (complete pipeline)

All models support `from_dict()` and `to_dict()` for serialization.

## Strategy Interfaces

### FetchStrategy (`fetch/base.py`)
```python
def fetch(request: FetchRequest) -> FetchResult
```
- Downloads and extracts submissions from LMS
- Implementations: `ClassroomFetchStrategy`, `CanvasFetchStrategy`, `CustomLMSFetchStrategy`

### EvaluateStrategy (`evaluate/base.py`)
```python
def evaluate(request: EvaluationRequest) -> EvaluationResult
```
- Processes files, extracts requirements, builds prompts, calls LLM
- Implementations: `GeminiEvaluateStrategy`, `OpenAIEvaluateStrategy`, `AnthropicEvaluateStrategy`

### GradeStrategy (`grade/base.py`)
```python
def grade(request: GradeRequest) -> GradeResult
```
- Calculates final grade, scales to max points, persists to storage
- Implementations: `CSVGradeStrategy`, `SQLiteGradeStrategy`, `ClassroomGradeStrategy`, `CompositeGradeStrategy`

## Configuration System

### Python Class Configuration
```python
from .config import GradingConfig
from .fetch import ClassroomFetchStrategy
from .evaluate import GeminiEvaluateStrategy
from .grade import CompositeGradeStrategy, CSVGradeStrategy, ClassroomGradeStrategy

config = GradingConfig(
    fetch_strategy=ClassroomFetchStrategy(),
    evaluate_strategy=GeminiEvaluateStrategy(project_type="Laravel"),
    grade_strategy=CompositeGradeStrategy([
        CSVGradeStrategy(report_path='reports/grading.csv'),
        ClassroomGradeStrategy()
    ])
)
```

### JSON Configuration
```json
{
  "fetch": {
    "type": "classroom",
    "temp_dir": "tmp/autograder"
  },
  "evaluate": {
    "type": "gemini",
    "project_type": "Laravel",
    "file_filter": {"type": "laravel"}
  },
  "grade": {
    "type": "composite",
    "strategies": [
      {"type": "csv", "report_path": "reports/grading.csv"},
      {"type": "classroom"}
    ]
  }
}
```

### Loading Configurations
```python
from .config import ConfigLoader

# Load from file (supports .py, .json, .yaml, .toml)
config = ConfigLoader.from_file('configs/laravel_gemini_classroom.json')

# Load from dict
config = ConfigLoader.from_dict(config_dict)
```

## Usage

### Basic Usage
```python
from  import GradingPipeline, GradingConfig, ConfigLoader
from .types import Submission, Course, Coursework, Student

# Load configuration
config = ConfigLoader.from_file('configs/laravel_gemini_classroom.json')

# Create pipeline
pipeline = GradingPipeline(
    fetch_strategy=config.fetch_strategy,
    evaluate_strategy=config.evaluate_strategy,
    grade_strategy=config.grade_strategy
)

# Process submission
result = pipeline.process(
    submission=submission,
    course=course,
    coursework=coursework,
    student=student
)

# Check result
if result.status == ProcessingStatus.GRADED:
    print(f"Grade: {result.grade_result.final_grade.scaled_grade}")
```

### Using GradingRunner
```python
from .api import GradingRunner

# Initialize with config file
runner = GradingRunner('configs/laravel_gemini_classroom.json')

# Grade a submission
result = runner.grade(submission, course, coursework, student)
```

## Integration Modules

### Google Services (`integrations/google/`)

**Authentication** (`auth.py`):
- `GoogleAuthenticator`: Handles OAuth2 flow
- Requires `credentials.json` and creates `token.json`
- Supports token refresh

**Classroom Service** (`classroom.py`):
- `ClassroomService`: Wraps Google Classroom API
- Methods: `get_course()`, `get_courses()`, `get_coursework()`, `get_coursework_submissions()`, `download_assignment_attachment()`, `update_grade()`
- Returns internal data models (`Course`, `Coursework`, `Submission`, `Student`)

**Gemini Service** (`gemini.py`):
- `GeminiService`: Wraps Google Gemini API
- Handles file extraction, prompt building, API calls, response parsing
- Uses internal components (FileFilterStrategy, RequirementsExtractor, PromptBuilder)

### File Utilities (`integrations/file_utils.py`)
- `sanitize_filename()`: Clean filenames for safe file system use
- `unzip_file()`: Extract archives (ZIP, RAR, 7z) with fallback methods

### CSV Report (`integrations/csv_report.py`)
- `CSVReport`: Write grading results to CSV files
- Methods: `write_result()`, `is_submission_processed()`

## Evaluation Components

### File Filter Strategies (`evaluate/components/file_filter.py`)
- `LaravelFileFilterStrategy`: Filters `.php`, `.blade.php`, excludes `vendor/`, `node_modules/`
- `IOSFileFilterStrategy`: Filters `.swift`, `.m`, `.h`, excludes `Pods/`, `DerivedData/`
- `GenericFileFilterStrategy`: Generic file filtering

### Requirements Extractor (`evaluate/components/requirements_extractor.py`)
- Priority: README.md in submission → Coursework description → Default message
- Supports extraction from zip files or extracted directories

### Prompt Builder (`evaluate/components/prompt_builder.py`)
- `LaravelTemplate`: Laravel-specific prompt with Portuguese summary requirement
- `DefaultTemplate`: Generic prompt template
- Supports custom templates from files

## Extending the System

### Adding a New LLM Provider

1. Create `evaluate/newllm.py`:
```python
from .base import EvaluateStrategy
from ..types import EvaluationRequest, EvaluationResult

class NewLLMEvaluateStrategy(EvaluateStrategy):
    def evaluate(self, request: EvaluationRequest) -> EvaluationResult:
        # Implementation
        pass
```

2. Update `evaluate/__init__.py` to export it

### Adding a New LMS Provider

1. Create `fetch/newlms.py`:
```python
from .base import FetchStrategy
from ..types import FetchRequest, FetchResult

class NewLMSFetchStrategy(FetchStrategy):
    def fetch(self, request: FetchRequest) -> FetchResult:
        # Implementation
        pass
```

2. Update `fetch/__init__.py` to export it

### Adding a New Storage Backend

1. Create `grade/newstorage.py`:
```python
from .base import GradeStrategy
from ..types import GradeRequest, GradeResult

class NewStorageGradeStrategy(GradeStrategy):
    def grade(self, request: GradeRequest) -> GradeResult:
        # Implementation
        pass
```

2. Update `grade/__init__.py` to export it

3. Update `config/loader.py` to support it in JSON/YAML configs

## Key Design Decisions

1. **Self-Contained**: All dependencies integrated internally, no external `helpers` imports
2. **Strategy Pattern**: Easy to swap implementations
3. **Data Model Separation**: Types are separate from implementations
4. **Configuration Flexibility**: Multiple formats for different use cases
5. **Error Handling**: Custom exceptions with detailed error information
6. **Logging**: Structured logging throughout
7. **Type Safety**: Type hints everywhere, dataclasses for data models

## Current Implementation Status

### ✅ Implemented
- Core pipeline orchestration
- Data models (all types)
- Google Classroom fetch strategy
- Google Gemini evaluate strategy
- CSV, SQLite, Classroom grade strategies
- Composite grade strategy
- Configuration system (Python, JSON, YAML, TOML)
- File utilities
- Evaluation components (file filter, requirements extractor, prompt builder)
- Google services integration (auth, classroom, gemini)
- CSV report writer
- Example configurations

### 🚧 Placeholders (Ready for Implementation)
- Canvas fetch strategy
- Custom LMS fetch strategy
- OpenAI evaluate strategy
- Anthropic evaluate strategy

### 🔮 Future Enhancements
- Async support for batch processing
- Caching of extracted submissions
- Progress tracking for long operations
- Retry logic for transient failures
- Unit and integration tests
- API server implementation

## Dependencies

### Required
- `google-auth`, `google-auth-oauthlib` - Google authentication
- `google-api-python-client` - Google APIs (Classroom, Drive)
- `google-genai` - Google Gemini API
- `python-dotenv` - Environment variable management

### Optional
- `pyyaml` - YAML config support
- `tomli` - TOML config support
- `python-magic` - File type detection (optional)

## Configuration Examples

See `configs/` directory for complete examples:
- Laravel + Gemini + Classroom (Python, JSON, YAML)
- iOS + Gemini + Classroom (Python, JSON, YAML)

## Important Notes

1. **Authentication**: Google services require `credentials.json` and generate `token.json`
2. **Environment Variables**: Gemini API requires `GEMINI_API_KEY` in `.env` or environment
3. **File Paths**: All paths are relative to the script execution directory
4. **Error Handling**: All strategies return result objects with success/error flags
5. **Logging**: Uses structured logging, can be configured via `utils/logger.py`

## Testing the System

```python
# Example: Test with a simple configuration
from  import GradingRunner
from .types import Submission, Course, Coursework, Student

runner = GradingRunner('configs/laravel_gemini_classroom.json')

# Create test data
submission = Submission(
    id="test_submission",
    course_id="test_course",
    coursework_id="test_coursework",
    student_id="test_student",
    state="TURNED_IN"
)

course = Course(id="test_course", name="Test Course")
coursework = Coursework(
    id="test_coursework",
    course_id="test_course",
    title="Test Assignment",
    max_points=10.0
)
student = Student(id="test_student", name="Test Student")

# Process
result = runner.grade(submission, course, coursework, student)
print(f"Status: {result.status.value}")
```

## Next Steps for Development

1. **Add Tests**: Create unit tests for strategies and integration tests for pipeline
2. **Implement Placeholders**: Add Canvas, OpenAI, Anthropic implementations
3. **Add Async Support**: Implement async versions for better performance
4. **Add API Server**: Create FastAPI/Flask server using `api/endpoints.py`
5. **Add Monitoring**: Add metrics and monitoring capabilities
6. **Add Documentation**: Expand docstrings and create user guide

## File Locations Reference

- **Main Entry Point**: `refactor_autograder/__init__.py`
- **Pipeline**: `core/pipeline.py`
- **Config Loader**: `config/loader.py`
- **Runner**: `api/runner.py`
- **Google Services**: `integrations/google/`
- **File Utils**: `integrations/file_utils.py`
- **CSV Report**: `integrations/csv_report.py`

This context should be sufficient to continue building on top of this architecture.

