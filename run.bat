@echo off
echo   Emotion Jukebox v2 - Setup ^& Launcher    

python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [!] Error: Python could not be found. Please install Python.
    pause
    exit /b 1
)

IF NOT EXIST "venv\" (
    echo [*] Creating virtual environment...
    python -m venv venv
)

echo [*] Activating virtual environment...
call venv\Scripts\activate.bat

echo [*] Installing dependencies (this may take a few minutes on first run)...
python -m pip install --upgrade pip -q
pip install -r requirements.txt -q

echo [*] Launching Emotion Jukebox...
python app.py

pause
