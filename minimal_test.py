#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""最简单的测试"""

import sys
print("测试开始...")

from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel
from PyQt5.QtCore import Qt

print("PyQt5导入成功")

app = QApplication(sys.argv)
print("QApplication创建成功")

window = QMainWindow()
window.setWindowTitle("验证码识别工具测试")
window.resize(400, 300)

label = QLabel("如果你看到这个窗口，说明程序正常工作！")
label.setAlignment(Qt.AlignCenter)
window.setCentralWidget(label)

print("窗口创建成功")
window.show()
print("窗口已显示")

print("进入主循环...")
sys.exit(app.exec_())
