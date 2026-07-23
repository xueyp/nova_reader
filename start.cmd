@echo off
setlocal

set "SCRIPT_DIR=%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found.
    pause
    exit /b 1
)

python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo Error: tkinter not available. Reinstall Python with tkinter support.
    pause
    exit /b 1
)

python -u "%SCRIPT_DIR%src\main\main.py" gui
endlocal
