@echo off
chcp 65001 >nul 2>&1
title Legal Anonymizer - Environment Setup
cd /d "%~dp0"

echo.
echo   ========================================
echo     Legal Anonymizer - Environment Setup
echo   ========================================
echo.

if exist ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe -c "import flask, fitz, docx" >nul 2>&1
    if not errorlevel 1 (
        echo   [OK] Environment is already ready.
        goto :finish
    )
    echo   [..] Existing environment is incomplete. Reinstalling dependencies...
    goto :install_deps
)

set "PYTHON_CMD="
where py >nul 2>&1 && set "PYTHON_CMD=py -3"
if "%PYTHON_CMD%"=="" (
    where python >nul 2>&1 && set "PYTHON_CMD=python"
)
if "%PYTHON_CMD%"=="" (
    where python3 >nul 2>&1 && set "PYTHON_CMD=python3"
)
if "%PYTHON_CMD%"=="" (
    echo   [ERROR] Python was not found.
    echo.
    echo   1. Go to https://www.python.org/downloads/
    echo   2. Install Python 3.9 or newer.
    echo   3. Enable "Add Python to PATH" during installation.
    echo   4. Run this script again.
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('%PYTHON_CMD% --version 2^>^&1') do set "PYVER=%%i"
echo   [OK] %PYVER%

echo   [..] Creating local virtual environment...
%PYTHON_CMD% -m venv .venv
if errorlevel 1 (
    echo   [ERROR] Could not create the virtual environment.
    echo   Try installing Python again with the standard installer from python.org.
    pause
    exit /b 1
)
echo   [OK] Virtual environment created.

:install_deps
echo.
echo   [..] Installing Python dependencies. This can take 3-5 minutes on first run...
.venv\Scripts\python.exe -m pip install --upgrade pip -q
.venv\Scripts\python.exe -m pip install -r requirements.txt -q
if errorlevel 1 (
    echo   [ERROR] Dependency installation failed.
    echo   Re-run this script from a normal Command Prompt and review the error above.
    pause
    exit /b 1
)
echo   [OK] Dependencies installed.

echo.
echo   [..] Verifying core packages...
.venv\Scripts\python.exe -c "import flask, fitz, docx" >nul 2>&1
if errorlevel 1 (
    echo   [ERROR] Verification failed. Some packages are missing.
    pause
    exit /b 1
)
echo   [OK] Core packages verified.

:finish
if not exist inbox mkdir inbox
if not exist output mkdir output
if not exist uploads mkdir uploads

echo.
echo   ========================================
echo     Setup complete.
echo   ========================================
echo.
pause
