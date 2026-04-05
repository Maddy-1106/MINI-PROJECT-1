@echo off
cd /d "%~dp0"
echo Starting Livestock Telemetry Simulator...
echo.
call venv\Scripts\activate.bat
cd simulator
python sim.py --backend http://localhost:8000 --rate 5
pause
