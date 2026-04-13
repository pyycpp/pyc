#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试所有工具是否能正常导入"""

import sys
from pathlib import Path

output_lines = []
output_lines.append("=" * 60)
output_lines.append("验证码识别系统 - 模块测试")
output_lines.append("=" * 60)

errors = []

output_lines.append("")
output_lines.append("1. 测试 PyQt5 导入...")
try:
    from PyQt5.QtWidgets import QApplication
    output_lines.append("   PyQt5 导入成功")
except ImportError as e:
    output_lines.append("   PyQt5 导入失败: " + str(e))
    errors.append("PyQt5")

output_lines.append("")
output_lines.append("2. 测试 Pillow 导入...")
try:
    from PIL import Image
    output_lines.append("   Pillow 导入成功")
except ImportError as e:
    output_lines.append("   Pillow 导入失败: " + str(e))
    errors.append("Pillow")

output_lines.append("")
output_lines.append("3. 测试 tkinter 导入...")
try:
    import tkinter as tk
    output_lines.append("   tkinter 导入成功")
except ImportError as e:
    output_lines.append("   tkinter 导入失败: " + str(e))
    errors.append("tkinter")

output_lines.append("")
output_lines.append("4. 测试截图工具模块...")
try:
    from screenshot_tool import ScreenshotTool
    output_lines.append("   screenshot_tool 导入成功")
except Exception as e:
    output_lines.append("   screenshot_tool 导入失败: " + str(e))
    errors.append("screenshot_tool")

output_lines.append("")
output_lines.append("5. 测试标注工具模块...")
try:
    from label_tool import CaptchaLabelTool
    output_lines.append("   label_tool 导入成功")
except Exception as e:
    output_lines.append("   label_tool 导入失败: " + str(e))
    errors.append("label_tool")

output_lines.append("")
output_lines.append("6. 测试数据集准备模块...")
try:
    from prepare_dataset import CaptchaDatasetPreparer
    output_lines.append("   prepare_dataset 导入成功")
except Exception as e:
    output_lines.append("   prepare_dataset 导入失败: " + str(e))
    errors.append("prepare_dataset")

output_lines.append("")
output_lines.append("7. 检查目录结构...")
base_dir = Path(__file__).parent
screenshots_dir = base_dir / "screenshots"
labels_dir = base_dir / "labels"

screenshots_dir.mkdir(exist_ok=True)
labels_dir.mkdir(exist_ok=True)
output_lines.append("   screenshots 目录: " + str(screenshots_dir))
output_lines.append("   labels 目录: " + str(labels_dir))

output_lines.append("")
output_lines.append("=" * 60)
if errors:
    output_lines.append("测试完成，有 " + str(len(errors)) + " 个错误: " + str(errors))
    output_lines.append("")
    output_lines.append("请运行以下命令安装缺失的依赖:")
    output_lines.append("  pip install PyQt5 Pillow")
else:
    output_lines.append("所有模块测试通过!")
output_lines.append("=" * 60)

result = "\n".join(output_lines)
print(result)

with open("test_result.txt", "w", encoding="utf-8") as f:
    f.write(result)
