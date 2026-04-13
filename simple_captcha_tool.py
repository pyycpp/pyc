#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简化版验证码识别工具 - 用于测试"""

import sys
import os

print("=" * 50)
print("验证码识别工具 - 简化版")
print("=" * 50)

# 检查依赖
print("\n检查依赖...")
try:
    from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QFrame
    from PyQt5.QtCore import Qt
    from PyQt5.QtGui import QFont
    print("  ✓ PyQt5")
except ImportError as e:
    print(f"  ✗ PyQt5: {e}")
    sys.exit(1)

try:
    from predict import CaptchaRecognizer
    print("  ✓ CaptchaRecognizer")
except ImportError as e:
    print(f"  ✗ CaptchaRecognizer: {e}")

try:
    import pyautogui
    print("  ✓ pyautogui")
except ImportError:
    print("  - pyautogui (可选)")

try:
    import keyboard
    print("  ✓ keyboard")
except ImportError:
    print("  - keyboard (可选)")

print("\n创建应用程序...")

class SimpleWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("验证码识别工具")
        self.setMinimumSize(800, 600)
        
        # 中央控件
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout(central)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title = QLabel("验证码识别工具")
        title.setFont(QFont("Microsoft YaHei", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 状态
        self.status_label = QLabel("准备就绪")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        # 结果显示
        self.result_input = QLineEdit()
        self.result_input.setPlaceholderText("识别结果将显示在这里...")
        self.result_input.setFont(QFont("Consolas", 20))
        self.result_input.setMinimumHeight(50)
        layout.addWidget(self.result_input)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        btn1 = QPushButton("截图识别")
        btn1.setMinimumHeight(40)
        btn1.clicked.connect(self.screenshot)
        btn_layout.addWidget(btn1)
        
        btn2 = QPushButton("复制结果")
        btn2.setMinimumHeight(40)
        btn2.clicked.connect(self.copy_result)
        btn_layout.addWidget(btn2)
        
        layout.addLayout(btn_layout)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background: #1a1a2e;
            }
            QLabel {
                color: white;
            }
            QLineEdit {
                background: #16213e;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding: 10px;
                color: #2ecc71;
                font-size: 18px;
            }
            QPushButton {
                background: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #2980b9;
            }
            QPushButton:pressed {
                background: #1a5276;
            }
        """)
        
        print("窗口创建完成")
    
    def screenshot(self):
        self.status_label.setText("截图功能需要完整版...")
    
    def copy_result(self):
        text = self.result_input.text()
        if text:
            QApplication.clipboard().setText(text)
            self.status_label.setText("已复制到剪贴板!")

# 创建应用
app = QApplication(sys.argv)
print("QApplication 创建完成")

window = SimpleWindow()
print("窗口创建完成")

window.show()
print("窗口已显示")

print("\n程序启动成功！")
print("=" * 50)

sys.exit(app.exec_())
