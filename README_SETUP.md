# Environment Setup Guide

## Quick Start

### 1. Run Setup Script

```bash
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all dependencies
- Create necessary directories
- Set up `.env` file from template

### 2. Configure Environment

Edit `.env` file and add your API keys:

```bash
# Required
GEMINI_API_KEY=your_actual_api_key_here

# Optional - adjust as needed
AUTOGRADER_PORT=8000
AUTOGRADER_RELOAD=true
```

### 3. Add Google Credentials

Place your `credentials.json` file in the project root:
```bash
cp /path/to/your/credentials.json .
```

### 4. Run the API

```bash
./run.sh
```

Or using Make:
```bash
make run
```

## Manual Setup

If you prefer to set up manually:

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Create Environment File

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 4. Create Directories

```bash
mkdir -p tmp/autograder reports logs
```

### 5. Run the API

```bash
cd ..
python -m refactor_autograder.main
```

## Using Make Commands

```bash
make setup    # Initial setup
make install  # Install/update dependencies
make run      # Run the API
make test     # Run tests
make clean    # Clean temporary files
make help     # Show all commands
```

## Environment Variables

See `.env.example` for all available environment variables:

- `AUTOGRADER_HOST` - Server host (default: 0.0.0.0)
- `AUTOGRADER_PORT` - Server port (default: 8000)
- `AUTOGRADER_RELOAD` - Enable auto-reload (default: false)
- `AUTOGRADER_WORKERS` - Number of workers (default: 1)
- `AUTOGRADER_LOG_LEVEL` - Log level (default: info)
- `AUTOGRADER_CONFIG` - Default config file path
- `GEMINI_API_KEY` - Google Gemini API key (required)

## Troubleshooting

### Virtual environment issues
```bash
# Remove and recreate
rm -rf venv
./setup.sh
```

### Import errors
Make sure you're running from the correct directory:
```bash
cd /home/natu/code/get-deliveries-py/eval_scripts/src/helpers
python -m refactor_autograder.main
```

### Port already in use
Change the port in `.env`:
```bash
AUTOGRADER_PORT=8001
```

### Missing credentials
Make sure `credentials.json` is in the project root and you've completed the OAuth flow to generate `token.json`.

