#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""检查 ONNX 模型结构"""

import onnxruntime as ort
import numpy as np

model_path = "best_model.onnx"

print("=" * 60)
print("ONNX 模型结构分析")
print("=" * 60)

# 加载模型
session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])

# 输入信息
print("\n【输入信息】")
for inp in session.get_inputs():
    print(f"  名称: {inp.name}")
    print(f"  形状: {inp.shape}")
    print(f"  类型: {inp.type}")

# 输出信息
print("\n【输出信息】")
for out in session.get_outputs():
    print(f"  名称: {out.name}")
    print(f"  形状: {out.shape}")
    print(f"  类型: {out.type}")

# 测试推理
print("\n【测试推理】")
input_name = session.get_inputs()[0].name
input_shape = session.get_inputs()[0].shape

# 创建测试输入
if input_shape[2] is not None and input_shape[3] is not None:
    h, w = input_shape[2], input_shape[3]
else:
    h, w = 640, 640

print(f"  输入尺寸: {h} x {w}")

dummy_input = np.random.randn(1, 3, h, w).astype(np.float32)

outputs = session.run(None, {input_name: dummy_input})

print(f"\n  输出数量: {len(outputs)}")

for i, output in enumerate(outputs):
    print(f"\n  输出 [{i}]:")
    print(f"    形状: {output.shape}")
    print(f"    数据类型: {output.dtype}")
    print(f"    值范围: [{output.min():.4f}, {output.max():.4f}]")
    
    # 显示一些样本值
    if len(output.shape) >= 2:
        print(f"    前5个值: {output.flatten()[:5]}")

print("\n" + "=" * 60)
