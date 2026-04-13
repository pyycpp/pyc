@echo off
chcp 65001 >nul
title 修复 DLL 问题
cd /d "%~dp0"

echo.
echo  ========================================
echo    修复 ONNX Runtime DLL 问题
echo  ========================================
echo.
echo  这个问题通常是因为缺少 Visual C++ 运行库
echo.
echo  请按照以下步骤操作：
echo.
echo  1. 下载并安装 Visual C++ Redistributable:
echo     https://aka.ms/vs/17/release/vc_redist.x64.exe
echo.
echo  2. 或者安装完整的 Visual Studio Build Tools:
echo     https://visualstudio.microsoft.com/downloads/
echo.
echo  3. 如果还是不行，可能需要降级到 Python 3.11 或 3.12
echo.
echo  ========================================
echo.

pause
