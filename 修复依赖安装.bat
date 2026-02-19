@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo Dependency Repair
echo ========================================

echo Installing from requirements.txt ...
pip install -r requirements.txt

echo Installing optional X scraper dependencies ...
pip install DrissionPage htmlrag -i https://pypi.tuna.tsinghua.edu.cn/simple

echo Done.
pause
