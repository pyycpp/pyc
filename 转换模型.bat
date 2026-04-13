@echo off
chcp 65001 >nul
title 模型转换工具
cd /d "%~dp0"

echo.
echo  ========================================
echo    PyTorch 模型转 ONNX 模型
echo  ========================================
echo.
echo  这个工具会将 .pt 模型转换为 .onnx 模型
echo  转换后就不需要 PyTorch DLL 了！
echo.

py convert_model.py

echo.
pause
