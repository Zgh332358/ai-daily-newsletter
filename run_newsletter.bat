@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo AI Newsletter - One Click Run
echo ========================================
echo.
echo This will ask you to choose:
echo 1) daily
echo 2) tri_daily
echo 3) weekly
echo.

python schedule_manager.py run-once

if %errorlevel% neq 0 (
    echo.
    echo Run failed. Check .env and logs.
) else (
    echo.
    echo Run finished.
)

pause
