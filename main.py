"""
Main entry point for running the Autograder API server.

Usage:
    # From refactor_autograder directory:
    PYTHONPATH=.. python main.py
    
    # From helpers directory (recommended):
    python -m refactor_autograder.main
    
    # Or with uvicorn directly (from refactor_autograder directory):
    uvicorn main:app --reload
    
    # Or with uvicorn using full module path:
    uvicorn refactor_autograder.api.app:app --host 0.0.0.0 --port 8000
"""

import os
import sys
from pathlib import Path

# Add parent directory to path to allow imports
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

import uvicorn
from uvicorn.config import Config

# Export app for uvicorn direct usage (e.g., uvicorn main:app)
# Must use full package path to maintain proper package structure
from refactor_autograder.api.app import app

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("AUTOGRADER_HOST", "0.0.0.0")
    port = int(os.getenv("AUTOGRADER_PORT", "8000"))
    reload = os.getenv("AUTOGRADER_RELOAD", "false").lower() == "true"
    workers = int(os.getenv("AUTOGRADER_WORKERS", "1"))
    log_level = os.getenv("AUTOGRADER_LOG_LEVEL", "info").lower()
    
    print(f"Starting Autograder API server on {host}:{port}")
    print(f"Reload: {reload}, Workers: {workers}")
    print(f"API docs available at: http://{host}:{port}/docs")
    
    if reload:
        # Configure reload exclusions to avoid watching temp files
        # Use Config object for better control
        config = Config(
            "refactor_autograder.api.app:app",
            host=host,
            port=port,
            reload=True,
            reload_excludes=["**/tmp/**", "*.pyc", "__pycache__/**", ".git/**", "venv/**", "*.log", "reports/**"],
            log_level=log_level
        )
        server = uvicorn.Server(config)
        server.run()
    else:
        uvicorn.run(
            "refactor_autograder.api.app:app",
            host=host,
            port=port,
            reload=False,
            workers=workers,
            log_level=log_level
        )

