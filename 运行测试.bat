@echo off
chcp 65001 >nul
title PyQt5测试
cd /d "%~dp0"

echo.
echo 正在运行PyQt5测试...
echo.

py test_gui.py

echo.
echo 程序已退出，退出码: %errorlevel%
echo.
pause
