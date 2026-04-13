@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动验证码识别工具...
python launcher.py 2>&1
if errorlevel 1 (
    echo.
    echo 程序运行出错！
    pause
) else (
    echo.
    echo 程序已正常退出。
)
