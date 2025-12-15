# Autograder API

FastAPI-based REST API for the autograder system.

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the API

### From the project root

```bash
# Using Python module
python -m refactor_autograder.main

# Or directly
python main.py
```

### Environment Variables

- `AUTOGRADER_HOST`: Server host (default: `0.0.0.0`)
- `AUTOGRADER_PORT`: Server port (default: `8000`)
- `AUTOGRADER_RELOAD`: Enable auto-reload (default: `false`)
- `AUTOGRADER_WORKERS`: Number of worker processes (default: `1`)
- `AUTOGRADER_LOG_LEVEL`: Log level (default: `info`)
- `AUTOGRADER_CONFIG`: Default config file path (optional)

### Using uvicorn directly

```bash
uvicorn refactor_autograder.api.app:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Health Check

```bash
GET /health
GET /
```

Returns:
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

### Grade Single Submission

```bash
POST /grade
```

Request body:
```json
{
  "submission": {
    "id": "submission_1",
    "course_id": "course_1",
    "coursework_id": "coursework_1",
    "student_id": "student_1",
    "state": "TURNED_IN"
  },
  "course": {
    "id": "course_1",
    "name": "Test Course"
  },
  "coursework": {
    "id": "coursework_1",
    "course_id": "course_1",
    "title": "Assignment",
    "max_points": 10.0
  },
  "student": {
    "id": "student_1",
    "name": "Test Student"
  },
  "config_path": "configs/laravel_gemini_classroom.json"
}
```

Response:
```json
{
  "success": true,
  "status": "GRADED",
  "submission_id": "submission_1",
  "processing_time": 1.5,
  "grade": 8.0,
  "max_points": 10.0,
  "result": { ... }
}
```

### Batch Grade

```bash
POST /grade/batch
```

Request body:
```json
{
  "items": [
    {
      "submission": { ... },
      "course": { ... },
      "coursework": { ... },
      "student": { ... }
    }
  ],
  "config_path": "configs/laravel_gemini_classroom.json"
}
```

Response:
```json
{
  "success": true,
  "total": 2,
  "successful": 2,
  "failed": 0,
  "results": [ ... ]
}
```

## Testing

Run tests:

```bash
# All tests
pytest

# With coverage
pytest --cov=refactor_autograder --cov-report=html

# Specific test file
pytest tests/test_api.py

# With verbose output
pytest -v
```

## API Documentation

Once the server is running, visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Example Usage

### Using curl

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
    }
  }'
```

### Using Python requests

```python
import requests

url = "http://localhost:8000/grade"
data = {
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
}

response = requests.post(url, json=data)
print(response.json())
```

