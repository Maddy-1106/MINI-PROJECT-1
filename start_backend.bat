@echo off
cd /d "%~dp0"
echo Starting Smart Livestock Dashboard Backend...
echo.
call venv\Scripts\activate.bat
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000
pause
