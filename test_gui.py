#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""最简单的PyQt5测试"""

import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("测试开始...")
print(f"Python: {sys.version}")
print(f"目录: {os.getcwd()}")

print("\n导入PyQt5...")
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt
print("导入成功!")

print("\n创建QApplication...")
app = QApplication(sys.argv)
print("创建成功!")

print("\n创建窗口...")
window = QMainWindow()
window.setWindowTitle("验证码识别工具 - 测试")
window.resize(500, 400)

central = QWidget()
window.setCentralWidget(central)
layout = QVBoxLayout(central)

label = QLabel("如果你看到这个窗口，说明程序正常工作！\n\n请点击下方按钮测试")
label.setAlignment(Qt.AlignCenter)
layout.addWidget(label)

btn = QPushButton("点击测试")
btn.clicked.connect(lambda: label.setText("按钮点击成功！程序正常运行！"))
layout.addWidget(btn)

window.setStyleSheet("""
    QMainWindow { background: #1a1a2e; }
    QLabel { color: white; font-size: 16px; }
    QPushButton { 
        background: #3498db; 
        color: white; 
        padding: 15px; 
        border-radius: 8px;
        font-size: 14px;
    }
    QPushButton:hover { background: #2980b9; }
""")

print("创建成功!")

print("\n显示窗口...")
window.show()
print("显示成功!")

print("\n进入主循环...")
print("(窗口应该已经显示在屏幕上)")

# 确保程序不会立即退出
ret = app.exec_()
print(f"程序退出，返回码: {ret}")
sys.exit(ret)
