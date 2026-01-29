@echo off
setlocal
cd /d "%~dp0"

echo ===========================================
echo      Chess AI One-Click Setup & Run
echo ===========================================

REM --- 1. Check for Python ---
set PYTHON_CMD=python
%PYTHON_CMD% --version >nul 2>&1
if %errorlevel% neq 0 (
    set PYTHON_CMD=py
    %PYTHON_CMD% --version >nul 2>&1
    if %errorlevel% neq 0 (
        set PYTHON_CMD=python3
        %PYTHON_CMD% --version >nul 2>&1
        if %errorlevel% neq 0 (
            echo [ERROR] Python not found! Please install Python and add it to PATH.
            echo         If installed from Microsoft Store, check "App Execution Aliases".
            pause
            exit /b 1
        )
    )
)
echo [INFO] Using Python command: %PYTHON_CMD%

REM --- 2. Setup Virtual Environment ---
if not exist "python_ai\venv" (
    echo [INFO] Creating virtual environment...
    %PYTHON_CMD% -m venv python_ai\venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create venv.
        pause
        exit /b 1
    )
) else (
    echo [INFO] Virtual environment already exists.
)

REM --- 3. Install Dependencies ---
echo [INFO] Installing dependencies...
call python_ai\venv\Scripts\activate.bat
pip install -r python_ai\requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

REM --- 4. Start Server and Frontend ---
echo [INFO] Starting Backend Server...
start "Chess AI Backend" cmd /k "call python_ai\venv\Scripts\activate.bat && python python_ai\server.py"

echo [INFO] Starting Frontend...
if not exist "node_modules" (
    echo [INFO] Installing Node.js dependencies...
    call npm install
)

echo [INFO] Launching Vite...
call npm run dev

pause
