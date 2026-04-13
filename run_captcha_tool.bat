@echo off
chcp 65001 >nul
title 验证码识别工具
cd /d "%~dp0"

echo ========================================
echo   验证码识别工具
echo ========================================
echo.
echo 正在启动...
echo.

python captcha_tool_simple.py

if errorlevel 1 (
    echo.
    echo 程序运行出错！
    pause
) else (
    echo.
    echo 程序已退出。
)
