@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo AI Newsletter - Simple Run
echo ========================================

echo Running with current .env settings ...
python main.py

if %errorlevel% neq 0 (
    echo Run failed. Check .env and logs.
) else (
    echo Run finished.
)

pause
