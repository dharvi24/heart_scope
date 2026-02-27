@echo off
echo Starting Cardio Prediction Backend Server...
echo.
cd /d %~dp0
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo Virtual environment activated.
) else (
    echo Virtual environment not found. Please create it first:
    echo python -m venv venv
    echo venv\Scripts\activate.bat
    echo pip install -r requirements.txt
    pause
    exit /b 1
)
echo.
echo Starting uvicorn server on http://127.0.0.1:8000
echo Press Ctrl+C to stop the server
echo.
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
