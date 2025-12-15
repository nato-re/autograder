# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables (optional):
```bash
export AUTOGRADER_CONFIG=configs/laravel_gemini_classroom.json
export GEMINI_API_KEY=your_api_key_here
```

## Running the API

### Option 1: Using main.py
```bash
python main.py
```

### Option 2: Using uvicorn directly
```bash
uvicorn refactor_autograder.api.app:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Using Python module
```bash
python -m refactor_autograder.main
```

## Access the API

- API Server: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing

Run tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=refactor_autograder --cov-report=html
```

## Example API Call

```bash
curl -X POST "http://localhost:8000/grade" \
  -H "Content-Type: application/json" \
  -d '{
    "submission": {
      "id": "sub_1",
      "course_id": "course_1",
      "coursework_id": "cw_1",
      "student_id": "student_1",
      "state": "TURNED_IN"
    },
    "course": {
      "id": "course_1",
      "name": "Test Course"
    },
    "coursework": {
      "id": "cw_1",
      "course_id": "course_1",
      "title": "Assignment",
      "max_points": 10.0
    },
    "student": {
      "id": "student_1",
      "name": "Test Student"
    },
    "config_path": "configs/laravel_gemini_classroom.json"
  }'
```

