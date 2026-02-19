@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo AI Newsletter - Quick Start
echo ========================================

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

if not exist .env (
    echo .env not found, creating from example.env ...
    copy /Y example.env .env >nul
    echo Please edit .env and set AI_API_KEY, then run again.
    pause
    exit /b 1
)

pip show feedparser >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing dependencies ...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Dependency installation failed.
        pause
        exit /b 1
    )
)

call run_newsletter.bat
