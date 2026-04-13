#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""调试 ONNX 模型输出"""

import onnxruntime as ort
import numpy as np
from PIL import Image

model_path = "best_model.onnx"
test_image = "screenshots/captcha_0001.png"

print("=" * 60)
print("调试 ONNX 识别")
print("=" * 60)

session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])
input_name = session.get_inputs()[0].name
output_names = [out.name for out in session.get_outputs()]

# 预处理图片
img = Image.open(test_image).convert('RGB')
img_size = 640
orig_size = img.size
ratio = min(img_size / orig_size[0], img_size / orig_size[1])
new_size = (int(orig_size[0] * ratio), int(orig_size[1] * ratio))
img_resized = img.resize(new_size, Image.Resampling.LANCZOS)

canvas = Image.new('RGB', (img_size, img_size), (114, 114, 114))
paste_x = (img_size - new_size[0]) // 2
paste_y = (img_size - new_size[1]) // 2
canvas.paste(img_resized, (paste_x, paste_y))

img_array = np.array(canvas, dtype=np.float32) / 255.0
img_array = np.transpose(img_array, (2, 0, 1))
img_array = np.expand_dims(img_array, axis=0)

print(f"输入形状: {img_array.shape}")

# 推理
outputs = session.run(output_names, {input_name: img_array})
output = outputs[0]

print(f"输出形状: {output.shape}")
print(f"输出值范围: [{output.min():.4f}, {output.max():.4f}]")

# 分析输出
preds = output[0].T  # (8400, 66)
print(f"\n转置后形状: {preds.shape}")

boxes = preds[:, :4]
obj_conf = preds[:, 4]
class_probs = preds[:, 5:]

print(f"\n边界框范围:")
print(f"  x_center: [{boxes[:, 0].min():.2f}, {boxes[:, 0].max():.2f}]")
print(f"  y_center: [{boxes[:, 1].min():.2f}, {boxes[:, 1].max():.2f}]")
print(f"  width:    [{boxes[:, 2].min():.2f}, {boxes[:, 2].max():.2f}]")
print(f"  height:   [{boxes[:, 3].min():.2f}, {boxes[:, 3].max():.2f}]")

print(f"\n置信度统计:")
print(f"  objectness: min={obj_conf.min():.4f}, max={obj_conf.max():.4f}, mean={obj_conf.mean():.4f}")
print(f"  高于0.01的数量: {(obj_conf > 0.01).sum()}")
print(f"  高于0.25的数量: {(obj_conf > 0.25).sum()}")

print(f"\n类别概率 shape: {class_probs.shape}")

# 尝试不同阈值
for threshold in [0.001, 0.01, 0.05, 0.1, 0.25]:
    mask = obj_conf > threshold
    count = mask.sum()
    if count > 0:
        max_probs = class_probs[mask].max(axis=1)
        print(f"\n阈值 {threshold}: {count} 个检测框, 最大类别概率均值={max_probs.mean():.4f}")
