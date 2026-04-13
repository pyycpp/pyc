@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动验证码识别工具...
echo.
python captcha_tool.py
echo.
echo 程序已退出，按任意键关闭...
pause >nul
