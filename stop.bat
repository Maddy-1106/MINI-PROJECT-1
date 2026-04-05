@echo off
echo ==================================================
echo Stopping Smart Livestock Dashboard System
echo ==================================================
echo.

:: Kill processes by Window Title. 
:: /T kills child processes (like python.exe)
:: /F forcefully terminates

echo [-] Stopping Backend...
taskkill /F /FI "WINDOWTITLE eq Livestock Backend*" /T >nul 2>&1

echo [-] Stopping Simulator...
taskkill /F /FI "WINDOWTITLE eq Livestock Simulator*" /T >nul 2>&1

echo.
echo System stopped successfully!
echo.
pause
