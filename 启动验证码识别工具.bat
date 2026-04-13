@echo off
chcp 65001 >nul
title 验证码识别工具
cd /d "%~dp0"

cls
echo.
echo  ========================================
echo    验证码识别工具 v1.0
echo  ========================================
echo.
echo  正在启动程序...
echo.

py captcha_tool.py

if %errorlevel% neq 0 (
    echo.
    echo  ========================================
    echo    程序运行出错！
    echo  ========================================
    echo.
    pause
)
