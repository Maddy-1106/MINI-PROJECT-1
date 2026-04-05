@echo off
cd /d "%~dp0"
echo ==================================================
echo Starting Smart Livestock Dashboard System
echo ==================================================
echo.

:: Start Backend
echo [-] Starting Backend...
start "Livestock Backend" cmd /c "call start_backend.bat"

:: Wait for backend to initialize
timeout /t 3 /nobreak >nul

:: Start Live Hardware Bridge
echo [-] Starting Live Hardware Connection...
start "Livestock Hardware Bridge" cmd /c "call start_hardware.bat"

:: (To use the random simulator instead, comment lines above and uncomment below)
:: echo [-] Starting Simulator...
:: start "Livestock Simulator" cmd /c "call start_simulator.bat"

:: Open Frontend (Using the new dashboard as requested)
echo [-] Opening Dashboard...
start "" "%~dp0frontend\login.html"

echo.
echo System started successfully!
echo Backend and Simulator are running in separate windows.
echo To stop the system, run stop.bat
echo.
pause
