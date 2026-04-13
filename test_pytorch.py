#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PyTorch 和模型测试脚本"""

import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 50)
print("PyTorch 和模型测试")
print("=" * 50)

# 测试 PyTorch
print("\n[1] 测试 PyTorch...")
try:
    import torch
    print(f"    PyTorch 版本: {torch.__version__}")
    print(f"    CUDA 可用: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"    GPU: {torch.cuda.get_device_name(0)}")
    print("    PyTorch 正常!")
except Exception as e:
    print(f"    PyTorch 错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试模型加载
print("\n[2] 测试模型加载...")
try:
    from predict import CaptchaRecognizer
    print("    CaptchaRecognizer 导入成功")
    
    recognizer = CaptchaRecognizer("best_model.pt")
    print("    创建识别器成功")
    
    result = recognizer.load_model()
    if result:
        print("    模型加载成功!")
    else:
        print("    模型加载失败!")
except Exception as e:
    print(f"    错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)
print("测试完成!")
print("=" * 50)
