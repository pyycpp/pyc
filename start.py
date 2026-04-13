#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""启动脚本"""

import sys
import os
import traceback

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("验证码识别工具启动器")
print("=" * 60)
print(f"Python版本: {sys.version}")
print(f"工作目录: {os.getcwd()}")
print()

try:
    print("[1/4] 导入PyQt5...")
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import Qt
    print("      成功!")
    
    print("[2/4] 创建QApplication...")
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    print("      成功!")
    
    print("[3/4] 导入主窗口...")
    from captcha_tool import CaptchaToolWindow
    print("      成功!")
    
    print("[4/4] 创建并显示窗口...")
    window = CaptchaToolWindow()
    window.show()
    print("      成功!")
    
    print()
    print("=" * 60)
    print("程序启动成功！")
    print("提示: 如果显示'识别器加载失败'，请检查PyTorch安装")
    print("=" * 60)
    
    sys.exit(app.exec_())
    
except Exception as e:
    print()
    print("=" * 60)
    print(f"错误: {e}")
    print("=" * 60)
    traceback.print_exc()
    input("\n按回车键退出...")
    sys.exit(1)
