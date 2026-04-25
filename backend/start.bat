@echo off
echo Starting ChronoLedger Backend Server...
echo.

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created.
    echo.
)

echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

echo Installing dependencies...
pip install -r requirements.txt
echo Dependencies installed.
echo.

echo Starting Flask server...
echo Server will run on http://localhost:5000
echo Press Ctrl+C to stop.
echo.

python app.py

pause
