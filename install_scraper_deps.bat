@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo Install X Scraper Dependencies
echo ========================================

echo [1/2] Install DrissionPage ...
pip install DrissionPage -i https://pypi.tuna.tsinghua.edu.cn/simple

echo [2/2] Install htmlrag ...
pip install htmlrag -i https://pypi.tuna.tsinghua.edu.cn/simple

echo Done.
pause
