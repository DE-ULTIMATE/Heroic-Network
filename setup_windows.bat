@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo          HEROIC NETWORK - SETUP
echo ============================================

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.11 or newer and enable "Add Python to PATH".
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 goto :error
)

echo Installing project packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo Created .env from .env.example
)

echo.
echo Setup complete. Starting Heroic Network...
echo Open http://127.0.0.1:5000 in your browser.
".venv\Scripts\python.exe" app.py
goto :end

:error
echo.
echo Setup failed. Check the error above.
pause
exit /b 1

:end
pause
