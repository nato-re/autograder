.PHONY: help setup install run test clean

help:
	@echo "Autograder API - Available commands:"
	@echo ""
	@echo "  make setup     - Set up the environment (create venv, install deps)"
	@echo "  make install   - Install/update dependencies"
	@echo "  make run       - Run the API server"
	@echo "  make test      - Run tests"
	@echo "  make clean     - Clean up temporary files"
	@echo "  make help      - Show this help message"

setup:
	@echo "🚀 Setting up environment..."
	@bash setup.sh

install:
	@echo "📥 Installing dependencies..."
	@if [ ! -d "venv" ]; then \
		python3 -m venv venv; \
	fi
	@source venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt
	@echo "✅ Dependencies installed"

run:
	@echo "🚀 Starting API server..."
	@bash run.sh

test:
	@echo "🧪 Running tests..."
	@if [ ! -d "venv" ]; then \
		echo "❌ Virtual environment not found. Run 'make setup' first"; \
		exit 1; \
	fi
	@source venv/bin/activate && pytest

clean:
	@echo "🧹 Cleaning up..."
	@rm -rf __pycache__ */__pycache__ */*/__pycache__
	@rm -rf .pytest_cache
	@rm -rf .coverage htmlcov
	@rm -rf tmp/autograder/*
	@echo "✅ Cleanup complete"

