#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PyQt5 诊断脚本
测试 PyQt5 环境是否正常工作
"""

import sys
import os
from pathlib import Path

# 获取脚本目录
SCRIPT_DIR = Path(__file__).parent.absolute()
LOG_FILE = SCRIPT_DIR / "pyqt5_diagnostic.log"

def write_log(msg):
    """写入日志文件"""
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")
        f.flush()

def main():
    # 清空日志文件
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("PyQt5 诊断报告\n")
        f.write("=" * 60 + "\n")
    
    write_log(f"Python 版本: {sys.version}")
    write_log(f"Python 路径: {sys.executable}")
    write_log(f"当前目录: {os.getcwd()}")
    write_log(f"脚本目录: {SCRIPT_DIR}")
    write_log("")
    
    # 测试 PyQt5 导入
    write_log("步骤 1: 测试 PyQt5 导入...")
    try:
        from PyQt5.QtWidgets import QApplication, QWidget, QLabel
        from PyQt5.QtCore import Qt
        from PyQt5.QtGui import QGuiApplication, QScreen
        write_log("  成功: PyQt5 模块导入成功")
    except ImportError as e:
        write_log(f"  失败: PyQt5 导入失败 - {e}")
        return False
    
    # 测试 QApplication 创建
    write_log("")
    write_log("步骤 2: 测试 QApplication 创建...")
    try:
        app = QApplication(sys.argv)
        write_log("  成功: QApplication 创建成功")
    except Exception as e:
        write_log(f"  失败: QApplication 创建失败 - {e}")
        return False
    
    # 测试屏幕检测
    write_log("")
    write_log("步骤 3: 测试屏幕检测...")
    try:
        screen = QGuiApplication.primaryScreen()
        if screen:
            geometry = screen.geometry()
            write_log(f"  成功: 检测到屏幕 {geometry.width()}x{geometry.height()}")
        else:
            write_log("  失败: 未检测到屏幕")
            return False
    except Exception as e:
        write_log(f"  失败: 屏幕检测失败 - {e}")
        return False
    
    # 测试简单窗口
    write_log("")
    write_log("步骤 4: 测试简单窗口创建...")
    try:
        widget = QWidget()
        widget.setWindowTitle("PyQt5 测试窗口")
        widget.resize(400, 300)
        
        label = QLabel("如果你能看到这个窗口，说明 PyQt5 工作正常！\n\n窗口将在 3 秒后自动关闭。", widget)
        label.setAlignment(Qt.AlignCenter)
        label.setGeometry(0, 0, 400, 300)
        
        widget.show()
        write_log("  成功: 窗口已创建并显示")
        write_log("  提示: 请检查是否有窗口弹出")
        
        # 3秒后关闭
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(3000, app.quit)
        
        app.exec_()
        write_log("  成功: 窗口测试完成")
    except Exception as e:
        write_log(f"  失败: 窗口创建失败 - {e}")
        import traceback
        write_log(traceback.format_exc())
        return False
    
    write_log("")
    write_log("=" * 60)
    write_log("诊断完成: 所有测试通过!")
    write_log("=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        print(f"诊断完成，结果已保存到: {LOG_FILE}")
        if success:
            print("所有测试通过!")
        else:
            print("部分测试失败，请查看日志文件")
    except Exception as e:
        write_log(f"诊断过程发生错误: {e}")
        import traceback
        write_log(traceback.format_exc())
        print(f"诊断失败: {e}")
