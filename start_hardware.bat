@echo off
cd /d "%~dp0"
echo Starting Live Hardware Bridge...
echo.
echo Make sure you are connected to the hardware WiFi (so 192.168.4.1 is reachable).
echo.
call venv\Scripts\activate.bat
cd simulator
python hardware_bridge.py --backend http://localhost:8000 --rate 2
pause
