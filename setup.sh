#!/bin/bash

echo "===================================="
echo "  ServiceHub Marketplace Setup"
echo "===================================="
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from your package manager"
    exit 1
fi

echo "Creating virtual environment..."
python3 -m venv venv

echo
echo "Activating virtual environment..."
source venv/bin/activate

echo
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo
echo "Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Please edit .env file with your database credentials"
fi

echo
echo "Initializing database..."
export FLASK_APP=run.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

echo
echo "Seeding database with initial data..."
flask seed-db

echo
echo "===================================="
echo "  Setup Complete!"
echo "===================================="
echo
echo "To start the application:"
echo "1. Run: source venv/bin/activate"
echo "2. Run: python run.py"
echo
echo "Or use the start script: ./start.sh"
echo