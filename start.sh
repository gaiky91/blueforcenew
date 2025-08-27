#!/bin/bash

echo "Starting ServiceHub Marketplace..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run ./setup.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Set environment variables
export FLASK_APP=run.py
export FLASK_ENV=development

# Start the application
echo
echo "===================================="
echo "  ServiceHub Marketplace"
echo "  Running on http://localhost:5000"
echo "===================================="
echo
echo "Press Ctrl+C to stop the server"
echo

python run.py