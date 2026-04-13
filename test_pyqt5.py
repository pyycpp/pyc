#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断 PyQt5 环境"""

import sys
import os

log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pyqt5_test_log.txt")
log_file = open(log_path, "w", encoding="utf-8")

def log(msg):
    try:
        print(msg)
    except:
        pass
    log_file.write(msg + "\n")
    log_file.flush()

log("=== PyQt5 环境诊断 ===")
log("Python 路径: " + str(sys.executable))
log("Python 版本: " + str(sys.version))
log("当前目录: " + str(os.getcwd()))
log("日志文件: " + log_path)

log("")
log("测试 PyQt5 导入...")
try:
    from PyQt5.QtWidgets import QApplication, QLabel, QWidget
    from PyQt5.QtCore import Qt
    log("PyQt5 导入成功")
except ImportError as e:
    log("PyQt5 导入失败: " + str(e))
    log_file.close()
    sys.exit(1)

log("")
log("创建 QApplication...")
try:
    app = QApplication(sys.argv)
    log("QApplication 创建成功")
except Exception as e:
    log("QApplication 创建失败: " + str(e))
    log_file.close()
    sys.exit(1)

log("")
log("检查屏幕...")
try:
    from PyQt5.QtGui import QGuiApplication
    screen = QGuiApplication.primaryScreen()
    if screen:
        log("屏幕尺寸: " + str(screen.geometry().width()) + "x" + str(screen.geometry().height()))
    else:
        log("未检测到屏幕!")
except Exception as e:
    log("屏幕检测失败: " + str(e))

log("")
log("创建简单窗口测试...")
try:
    widget = QWidget()
    widget.setWindowTitle("PyQt5 Test")
    widget.resize(300, 200)
    
    label = QLabel("PyQt5 OK!", widget)
    label.setAlignment(Qt.AlignCenter)
    label.setGeometry(10, 80, 280, 40)
    
    widget.show()
    log("窗口已创建并显示")
    log("等待 3 秒...")
    
    from PyQt5.QtCore import QTimer
    QTimer.singleShot(3000, app.quit)
    
    app.exec_()
    log("测试完成!")
except Exception as e:
    log("窗口创建失败: " + str(e))
    import traceback
    log(traceback.format_exc())

log_file.close()
