@echo off
chcp 65001 >nul
title MediaCrawler 增强版GUI
color 0A

echo.
echo ========================================
echo   MediaCrawler 增强版控制面板 v2.0
echo ========================================
echo.
echo [启动中] 正在加载GUI界面...
echo.

cd /d "%~dp0"
python gui_enhanced.py

if errorlevel 1 (
    echo.
    echo [错误] 启动失败！
    echo.
    echo 可能原因：
    echo 1. Python未安装或不在PATH中
    echo 2. 依赖包未安装
    echo.
    echo 解决方案：
    echo 1. 运行 环境检查.bat
    echo 2. 安装依赖：pip install -r requirements.txt
    echo.
    pause
)


