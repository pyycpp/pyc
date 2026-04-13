#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简单PyQt5测试"""

import sys
print("测试开始...")

from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QPushButton
from PyQt5.QtCore import Qt
print("PyQt5导入成功")

app = QApplication(sys.argv)
print("QApplication创建成功")

window = QWidget()
window.setWindowTitle("测试窗口")
window.resize(300, 200)

layout = QVBoxLayout()
label = QLabel("如果你看到这个窗口，说明PyQt5正常工作！")
label.setAlignment(Qt.AlignCenter)
layout.addWidget(label)

btn = QPushButton("关闭")
btn.clicked.connect(window.close)
layout.addWidget(btn)

window.setLayout(layout)
window.show()
print("窗口已显示")

sys.exit(app.exec_())
