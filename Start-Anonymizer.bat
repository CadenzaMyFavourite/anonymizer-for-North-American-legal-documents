@echo off
chcp 65001 >nul 2>&1
title Legal Anonymizer - Starting
cd /d "%~dp0"

echo.
echo   ========================================
echo     Legal Anonymizer - Starting
echo     North American legal document edition
echo   ========================================
echo.

set "PYTHON_CMD="

if exist ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe -c "import flask, fitz, docx" >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON_CMD=.venv\Scripts\python.exe"
        echo   [OK] Using local virtual environment.
    )
)

if "%PYTHON_CMD%"=="" (
    echo   [..] Local environment is missing or incomplete.
    echo   [..] Running setup. This can take several minutes the first time.
    call "%~dp0setup.bat"
    if exist ".venv\Scripts\python.exe" (
        set "PYTHON_CMD=.venv\Scripts\python.exe"
    )
)

if "%PYTHON_CMD%"=="" (
    where py >nul 2>&1 && set "PYTHON_CMD=py -3"
)
if "%PYTHON_CMD%"=="" (
    where python >nul 2>&1 && set "PYTHON_CMD=python"
)
if "%PYTHON_CMD%"=="" (
    echo   [ERROR] Python was not found.
    echo.
    echo   Install Python 3.9 or newer from:
    echo   https://www.python.org/downloads/
    echo.
    echo   During installation, enable "Add Python to PATH".
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('%PYTHON_CMD% --version 2^>^&1') do set "PYVER=%%i"
echo   [OK] %PYVER%

if not exist inbox mkdir inbox
if not exist output mkdir output
if not exist uploads mkdir uploads

if not exist ".user_config" (
    echo.
    echo   ========================================
    echo     First-run configuration
    echo   ========================================
    echo.
    echo   The built-in rule layer already detects common North American
    echo   legal PII: English names, romanized Chinese names, US/Canada
    echo   addresses, phone numbers, SSN/SIN/ITIN/EIN, driver licenses,
    echo   court numbers, routing numbers, and API tokens.
    echo.
    echo   Optional: enable the local English LLM detector
    echo   (openai/privacy-filter, about 2.6 GB download on first use).
    echo   This can help with unusual free-form English prose.
    echo.
    set /p ENABLE_EN="  Enable optional English LLM detector? (y/N): "
    if /i "%ENABLE_EN%"=="y" (
        echo ENABLE_OPENAI=1>.user_config
        echo   [OK] Optional English LLM detector enabled.
    ) else (
        echo ENABLE_OPENAI=0>.user_config
        echo   [OK] Optional English LLM detector disabled.
    )
)

set "ENABLE_OPENAI=0"
for /f "tokens=2 delims==" %%i in (.user_config) do set "ENABLE_OPENAI=%%i"
set "ENABLE_OPENAI=%ENABLE_OPENAI%"

echo.
echo   [..] Starting local web app...
echo.
echo   ========================================
echo     The browser should open automatically.
echo     URL: http://127.0.0.1:8080
echo.
echo     Close this window to stop the app.
echo   ========================================
echo.

%PYTHON_CMD% web_app.py

echo.
echo   Legal Anonymizer has stopped.
pause
