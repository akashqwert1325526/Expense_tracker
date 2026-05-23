@echo off
echo Starting Expense Tracker Setup...

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in your PATH.
    pause
    exit /b
)

:: Install requirements
echo Installing dependencies...
pip install -r requirements.txt

:: Check for .env file
if not exist .env (
    echo ERROR: .env file missing! Please create one based on .env.example.
    pause
    exit /b
)

echo Launching Flask Server...
python app.py
pause