@echo off
echo Starting ServiceHub Marketplace...

:: Check if virtual environment exists
if not exist venv (
    echo Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Set environment variables
set FLASK_APP=run.py
set FLASK_ENV=development

:: Start the application
echo.
echo ====================================
echo  ServiceHub Marketplace
echo  Running on http://localhost:5000
echo ====================================
echo.
echo Press Ctrl+C to stop the server
echo.

python run.py