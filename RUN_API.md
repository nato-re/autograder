# How to Run the API

## Step 1: Install Dependencies

From the `refactor_autograder` directory:

```bash
pip install -r requirements.txt
```

Or install just the essentials:
```bash
pip install fastapi uvicorn pydantic
```

## Step 2: Run the API

You have **3 options** depending on where you run it from:

### Option A: Run from `refactor_autograder` directory (Current location)

```bash
# Make sure you're in: /home/natu/code/get-deliveries-py/eval_scripts/src/helpers/refactor_autograder
cd /home/natu/code/get-deliveries-py/eval_scripts/src/helpers/refactor_autograder

# Add parent directory to Python path and run
PYTHONPATH=/home/natu/code/get-deliveries-py/eval_scripts/src/helpers python main.py
```

### Option B: Run from `helpers` directory (Recommended)

```bash
# Go to parent directory
cd /home/natu/code/get-deliveries-py/eval_scripts/src/helpers

# Run as module
python -m refactor_autograder.main
```

### Option C: Use uvicorn directly

```bash
# From helpers directory
cd /home/natu/code/get-deliveries-py/eval_scripts/src/helpers

# Run with uvicorn
uvicorn refactor_autograder.api.app:app --host 0.0.0.0 --port 8000 --reload
```

## Step 3: Access the API

Once running, access:

- **API Server**: http://localhost:8000
- **Swagger UI** (Interactive docs): http://localhost:8000/docs
- **ReDoc** (Alternative docs): http://localhost:8000/redoc

## Environment Variables (Optional)

You can set these before running:

```bash
export AUTOGRADER_HOST=0.0.0.0
export AUTOGRADER_PORT=8000
export AUTOGRADER_RELOAD=true  # Enable auto-reload on code changes
export AUTOGRADER_LOG_LEVEL=info
export AUTOGRADER_CONFIG=configs/laravel_gemini_classroom.json
```

## Quick Test

After starting the server, test it:

```bash
# Health check
curl http://localhost:8000/health

# Or visit in browser
# http://localhost:8000/docs
```

## Troubleshooting

### Import errors?
Make sure you're running from the correct directory and Python can find the package.

### Port already in use?
Change the port:
```bash
export AUTOGRADER_PORT=8001
python main.py
```

### Module not found?
Install dependencies:
```bash
pip install -r requirements.txt
```

