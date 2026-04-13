@echo off
chcp 65001 >nul
title 安装依赖
cd /d "%~dp0"

echo.
echo  ========================================
echo    安装验证码识别工具所需依赖
echo  ========================================
echo.
echo  正在安装必要的 Python 包...
echo.

echo [1/4] 安装 PyQt5...
py -m pip install PyQt5 -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

echo [2/4] 安装 Pillow...
py -m pip install Pillow -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

echo [3/4] 安装 numpy...
py -m pip install numpy -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

echo [4/4] 安装 ONNX Runtime（不需要 PyTorch！）...
py -m pip install onnxruntime -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

echo [可选] 安装 pyautogui（用于自动输入）...
py -m pip install pyautogui -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

echo [可选] 安装 keyboard（用于全局快捷键）...
py -m pip install keyboard -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

echo  ========================================
echo    安装完成！
echo  ========================================
echo.
echo  注意: 这个版本不需要 PyTorch！
echo  使用 ONNX Runtime 代替，更轻量更稳定！
echo.

pause
