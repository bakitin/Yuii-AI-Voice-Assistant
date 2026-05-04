@echo off
REM Quick start script for Yuii
REM Optimized workflow with X/Y controls

echo.
echo ================================================
echo           YUII - AI Voice Assistant
echo ================================================
echo.

REM Check virtual environment
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found
    echo.
    echo Please run first:
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo [1/3] Activating virtual environment...
call venv\Scripts\activate.bat

REM Check Python availability
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found
    pause
    exit /b 1
)

echo [2/3] Checking dependencies...
python -c "import ollama, openai, faster_whisper, sounddevice" 2>nul
if errorlevel 1 (
    echo.
    echo [WARNING] Some dependencies are missing
    echo Installing required dependencies...
    pip install -r requirements.txt
)

echo [3/3] Starting Yuii...
echo.
echo ================================================
echo  Controls:
echo    X - Start recording
echo    Y - Stop recording and process
echo    Ctrl+C - Exit
echo ================================================
echo.

REM Run Yuii
python main.py

REM Pause on error
if errorlevel 1 (
    echo.
    echo [ERROR] Yuii exited with errors
    pause
)
