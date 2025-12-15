# API Endpoints for Batch Grading

All batch grading functionality is now available through the FastAPI endpoints.

## Grade by Course Filter Endpoint

### Endpoint: `POST /grade/by-course-filter`

Grade all courseworks from courses matching a filter, optionally filtered by date range.

### Request Body

```json
{
  "course_name_filter": "3D2",
  "start_date": "2024-01-01",
  "end_date": "2024-12-31",
  "submission_states": ["TURNED_IN"],
  "config_path": "configs/laravel_gemini_classroom.json"
}
```

### Parameters

- `course_name_filter` (required): Filter string to match course names (e.g., "3D2")
- `start_date` (optional): Start date for coursework filter (YYYY-MM-DD)
- `end_date` (optional): End date for coursework filter (YYYY-MM-DD)
- `submission_states` (optional): Filter submissions by state (e.g., ["TURNED_IN", "NEW"])
- `config_path` (optional): Path to grading configuration file
- `config_data` (optional): Grading configuration as dict (alternative to config_path)

### Response

```json
{
  "success": true,
  "course_name_filter": "3D2",
  "courses_found": 2,
  "courseworks_found": 5,
  "total_submissions": 15,
  "successful": 14,
  "failed": 1,
  "courses_processed": [
    {
      "course_id": "123456789",
      "course_name": "Programação Web 3D2",
      "courseworks_processed": 3,
      "submissions_processed": 10,
      "successful": 9,
      "failed": 1
    }
  ],
  "summary": {
    "courses_found": 2,
    "courseworks_found": 5,
    "total_submissions": 15,
    "successful": 14,
    "failed": 1,
    "success_rate": 93.3
  }
}
```

### Example Usage

#### Using curl

```bash
curl -X POST "http://localhost:8000/grade/by-course-filter" \
  -H "Content-Type: application/json" \
  -d '{
    "course_name_filter": "3D2",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "submission_states": ["TURNED_IN"],
    "config_path": "configs/laravel_gemini_classroom.json"
  }'
```

#### Using Python requests

```python
import requests

url = "http://localhost:8000/grade/by-course-filter"
data = {
    "course_name_filter": "3D2",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "submission_states": ["TURNED_IN"],
    "config_path": "configs/laravel_gemini_classroom.json"
}

response = requests.post(url, json=data)
print(response.json())
```

### What It Does

1. Finds all courses matching the `course_name_filter`
2. Gets all courseworks for each course (optionally filtered by date range)
3. Gets all submissions for each coursework (optionally filtered by state)
4. Grades each submission using the configured strategy (Laravel Gemini, etc.)
5. Posts grades to Google Classroom and saves to CSV (as configured)
6. Returns a summary with statistics

### Notes

- All processing uses internal project code only
- Grades are posted to both Google Classroom and CSV report (as configured)
- Errors are logged but don't stop the batch process
- The endpoint processes all matching submissions synchronously
- For large batches, consider using background tasks (future enhancement)
