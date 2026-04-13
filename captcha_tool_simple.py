#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证码识别工具 - 超简化版"""

import sys
import os

# 切换到脚本目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 50)
print("验证码识别工具启动中...")
print("=" * 50)

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QPushButton, QLabel, QLineEdit, QHBoxLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

print("PyQt5 导入成功")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("验证码识别工具")
        self.setMinimumSize(600, 400)
        
        # 中央控件
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout(central)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 设置深色主题
        self.setStyleSheet("""
            QMainWindow { background: #1a1a2e; }
            QLabel { color: white; }
            QLineEdit {
                background: #16213e;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding: 15px;
                color: #2ecc71;
                font-size: 24px;
                font-weight: bold;
            }
            QPushButton {
                background: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px 30px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background: #2980b9; }
        """)
        
        # 标题
        title = QLabel("验证码识别工具")
        title.setFont(QFont("Microsoft YaHei", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 图片预览区
        self.image_label = QLabel("点击下方按钮开始截图识别")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumHeight(150)
        self.image_label.setStyleSheet("""
            QLabel {
                background: #16213e;
                border: 2px dashed #0f3460;
                border-radius: 10px;
                color: #666;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.image_label)
        
        # 结果显示
        self.result_input = QLineEdit()
        self.result_input.setReadOnly(True)
        self.result_input.setPlaceholderText("识别结果将显示在这里...")
        self.result_input.setMinimumHeight(60)
        layout.addWidget(self.result_input)
        
        # 状态
        self.status_label = QLabel("状态: 就绪")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        btn1 = QPushButton("截图识别 (F1)")
        btn1.clicked.connect(self.screenshot)
        btn_layout.addWidget(btn1)
        
        btn2 = QPushButton("复制结果")
        btn2.clicked.connect(self.copy_result)
        btn_layout.addWidget(btn2)
        
        btn3 = QPushButton("自动输入")
        btn3.clicked.connect(self.auto_input)
        btn_layout.addWidget(btn3)
        
        layout.addLayout(btn_layout)
        
        # 尝试加载模型
        self.load_model()
        
        print("窗口创建完成")
        
    def load_model(self):
        try:
            from predict import CaptchaRecognizer
            self.recognizer = CaptchaRecognizer("best_model.pt")
            if self.recognizer.load_model():
                self.status_label.setText("状态: 模型已加载 ✓")
                print("模型加载成功")
            else:
                self.status_label.setText("状态: 模型加载失败")
        except Exception as e:
            self.status_label.setText(f"状态: {str(e)[:30]}")
            self.recognizer = None
            print(f"模型加载失败: {e}")
    
    def screenshot(self):
        self.status_label.setText("状态: 截图功能需要完整版...")
        # TODO: 实现截图功能
        
    def copy_result(self):
        text = self.result_input.text()
        if text:
            QApplication.clipboard().setText(text)
            self.status_label.setText("状态: 已复制到剪贴板 ✓")
    
    def auto_input(self):
        text = self.result_input.text()
        if text:
            try:
                import pyautogui
                import time
                time.sleep(0.1)
                pyautogui.typewrite(text)
                self.status_label.setText("状态: 已自动输入 ✓")
            except Exception as e:
                self.status_label.setText(f"状态: 输入失败 - {str(e)[:20]}")

# 主程序
print("创建QApplication...")
app = QApplication(sys.argv)
app.setStyle('Fusion')

print("创建窗口...")
window = MainWindow()

print("显示窗口...")
window.show()

print("进入主循环...")
sys.exit(app.exec_())
