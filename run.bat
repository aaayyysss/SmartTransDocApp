@echo off
REM SmartTransDoc Startup Script for Windows

echo Starting SmartTransDoc...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Checking dependencies...
pip install -q -r requirements.txt

REM Run application
echo Launching application...
python main.py

pause
