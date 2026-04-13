#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""调试启动脚本 - 修复版：先加载 ONNX，再加载 PyQt5"""

import sys
import os
import traceback

os.chdir(os.path.dirname(os.path.abspath(__file__)))

log_file = open('debug_log.txt', 'w', encoding='utf-8')

def log(msg):
    print(msg)
    log_file.write(msg + '\n')
    log_file.flush()

try:
    log("=" * 60)
    log("验证码识别工具启动器")
    log("=" * 60)
    log(f"Python版本: {sys.version}")
    log(f"工作目录: {os.getcwd()}")
    log("")
    
    # 重要：先导入 ONNX 相关模块（必须在 PyQt5 之前！）
    log("[1/6] 预加载 ONNX Runtime...")
    try:
        import onnxruntime as ort
        log(f"      ✓ ONNX Runtime {ort.__version__}")
    except Exception as e:
        log(f"      - ONNX Runtime: {e}")
    
    log("[2/6] 导入PyQt5...")
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import Qt
    log("      成功!")
    
    log("[3/6] 设置高DPI...")
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    log("      成功!")
    
    log("[4/6] 创建QApplication...")
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    log("      成功!")
    
    log("[5/6] 导入captcha_tool...")
    import captcha_tool
    log(f"      成功! (ONNX可用: {captcha_tool.ONNX_AVAILABLE})")
    
    log("[6/6] 创建窗口...")
    window = captcha_tool.CaptchaToolWindow()
    log("      窗口创建成功!")
    
    window.show()
    log("      窗口已显示!")
    
    log("")
    log("=" * 60)
    log("程序启动成功！进入主循环...")
    log("=" * 60)
    log_file.close()
    
    ret = app.exec_()
    print(f"程序退出，返回码: {ret}")
    sys.exit(ret)
    
except Exception as e:
    log("")
    log("=" * 60)
    log(f"错误: {e}")
    log("=" * 60)
    traceback.print_exc()
    log_file.close()
    input("\n按回车键退出...")
    sys.exit(1)
