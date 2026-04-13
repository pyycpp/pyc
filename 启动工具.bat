@echo off
chcp 65001 >nul
title 验证码识别工具
cd /d "%~dp0"

echo.
echo  ========================================
echo    验证码识别工具 v1.0
echo  ========================================
echo.
echo  正在启动程序...
echo.

py debug_start.py

echo.
echo 程序已退出。
pause
