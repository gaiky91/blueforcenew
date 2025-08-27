@echo off
echo ====================================
echo  ServiceHub Marketplace Setup
echo ====================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Setting up environment variables...
if not exist .env (
    copy .env.example .env
    echo Please edit .env file with your database credentials
)

echo.
echo Initializing database...
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

echo.
echo Seeding database with initial data...
flask seed-db

echo.
echo ====================================
echo  Setup Complete!
echo ====================================
echo.
echo To start the application:
echo 1. Run: venv\Scripts\activate.bat
echo 2. Run: python run.py
echo.
echo Or use the start script: start.bat
echo.
pause