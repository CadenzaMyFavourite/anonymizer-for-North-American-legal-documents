@echo off
chcp 65001 >nul 2>&1
title Legal Anonymizer - Install
cd /d "%~dp0"

echo.
echo ========================================
echo Legal Anonymizer - Install
echo ========================================
echo.

call "%~dp0setup.bat"
if errorlevel 1 (
    echo.
    echo Installation failed.
    pause
    exit /b 1
)

echo.
set /p RUN_TEST="Run regression tests now? (Y/n): "
if "%RUN_TEST%"=="" set "RUN_TEST=y"

if /i "%RUN_TEST%"=="y" (
    echo.
    echo Running regression tests...
    if exist ".venv\Scripts\python.exe" (
        .venv\Scripts\python.exe test\runner.py
    ) else (
        python test\runner.py
    )
)

echo.
echo ========================================
echo Installation complete.
echo ========================================
echo.
echo Quick start:
echo   Start app:       Start-Anonymizer.bat
echo   CLI help:        python cli.py --help
echo   Anonymize PDF:   python cli.py anonymize input.pdf -o output.pdf
echo   Analyze PDF:     python cli.py analyze input.pdf
echo   List types:      python cli.py list-types
echo.
pause
