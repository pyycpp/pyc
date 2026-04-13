#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试脚本"""

import sys
import traceback

print("Python路径:", sys.executable)
print("开始测试...")

try:
    print("1. 导入 PyQt5...")
    from PyQt5.QtWidgets import QApplication
    print("   ✓ PyQt5 导入成功")
except Exception as e:
    print(f"   ✗ PyQt5 导入失败: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("2. 创建 QApplication...")
    app = QApplication(sys.argv)
    print("   ✓ QApplication 创建成功")
except Exception as e:
    print(f"   ✗ QApplication 创建失败: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("3. 导入 captcha_tool...")
    from captcha_tool import CaptchaToolWindow
    print("   ✓ captcha_tool 导入成功")
except Exception as e:
    print(f"   ✗ captcha_tool 导入失败: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("4. 创建主窗口...")
    window = CaptchaToolWindow()
    print("   ✓ 主窗口创建成功")
except Exception as e:
    print(f"   ✗ 主窗口创建失败: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n所有测试通过！正在显示窗口...")
window.show()
sys.exit(app.exec_())
