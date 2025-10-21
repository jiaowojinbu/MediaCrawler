@echo off
chcp 65001 >nul
title MediaCrawler 增强版控制面板

echo ============================================
echo   MediaCrawler 增强版控制面板
echo ============================================
echo.
echo 新功能：
echo   ✅ 整合关键词搜索和指定链接爬取
echo   ✅ 支持小红书和抖音指定链接
echo   ✅ 二级评论默认开启
echo   ✅ 更友好的界面设计
echo.
echo 正在启动GUI界面...
echo.

REM 尝试使用Python314
if exist "C:\Python314\python.exe" (
    echo 使用 Python 3.14
    "C:\Python314\python.exe" "%~dp0gui_enhanced.py"
) else (
    REM 尝试使用系统Python
    python "%~dp0gui_enhanced.py"
)

if errorlevel 1 (
    echo.
    echo ============================================
    echo   启动失败！
    echo ============================================
    echo.
    echo 可能的原因：
    echo   1. Python未安装或未配置环境变量
    echo   2. 缺少必要的依赖包
    echo.
    echo 解决方案：
    echo   1. 确保安装了Python 3.8+
    echo   2. 运行：pip install tkinter
    echo.
    pause
    exit /b 1
)

pause



