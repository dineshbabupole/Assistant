@echo off
title Jarvis Assistant

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Python environment not found.
    echo Follow the installation instructions first.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" main.py

echo.
echo Jarvis has stopped.
pause