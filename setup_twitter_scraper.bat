@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo X Scraper Setup
echo ========================================

echo [1/3] Install dependencies ...
pip install DrissionPage -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install htmlrag -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [2/3] Run scraper smoke test ...
python core/xcom_scraper.py

echo.
echo [3/3] Next steps:
echo - Set ENABLE_X_SCRAPER=true in .env
echo - Set X_USERS in .env (comma separated)
echo - Run: run_newsletter.bat
echo - See docs: docs/analysis/

pause
