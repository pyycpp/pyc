#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
绘制训练 Loss 曲线
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

results_path = Path(__file__).parent / 'runs' / 'detect' / 'train' / 'results.csv'
df = pd.read_csv(results_path)

df.columns = [c.strip() for c in df.columns]

print("=" * 60)
print("训练 Loss 分析")
print("=" * 60)

train_box_loss = df['train/box_loss']
train_cls_loss = df['train/cls_loss']
train_dfl_loss = df['train/dfl_loss']
val_box_loss = df['val/box_loss']
val_cls_loss = df['val/cls_loss']
val_dfl_loss = df['val/dfl_loss']

train_total_loss = train_box_loss + train_cls_loss + train_dfl_loss
val_total_loss = val_box_loss + val_cls_loss + val_dfl_loss

min_train_box = train_box_loss.min()
min_train_cls = train_cls_loss.min()
min_train_dfl = train_dfl_loss.min()
min_train_total = train_total_loss.min()

min_val_box = val_box_loss.min()
min_val_cls = val_cls_loss.min()
min_val_dfl = val_dfl_loss.min()
min_val_total = val_total_loss.min()

print(f"\n训练集 Loss 最低值:")
print(f"  Box Loss:  {min_train_box:.6f} (Epoch {train_box_loss.idxmin() + 1})")
print(f"  Cls Loss:  {min_train_cls:.6f} (Epoch {train_cls_loss.idxmin() + 1})")
print(f"  DFL Loss:  {min_train_dfl:.6f} (Epoch {train_dfl_loss.idxmin() + 1})")
print(f"  总 Loss:   {min_train_total:.6f} (Epoch {train_total_loss.idxmin() + 1})")

print(f"\n验证集 Loss 最低值:")
print(f"  Box Loss:  {min_val_box:.6f} (Epoch {val_box_loss.idxmin() + 1})")
print(f"  Cls Loss:  {min_val_cls:.6f} (Epoch {val_cls_loss.idxmin() + 1})")
print(f"  DFL Loss:  {min_val_dfl:.6f} (Epoch {val_dfl_loss.idxmin() + 1})")
print(f"  总 Loss:   {min_val_total:.6f} (Epoch {val_total_loss.idxmin() + 1})")

print(f"\n总训练轮数: {len(df)}")
print(f"最终学习率: {df['lr/pg0'].iloc[-1]:.8f}")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

epochs = range(1, len(df) + 1)

ax1 = axes[0, 0]
ax1.plot(epochs, train_box_loss, 'b-', label='Train Box Loss', linewidth=2)
ax1.plot(epochs, val_box_loss, 'r-', label='Val Box Loss', linewidth=2)
ax1.axhline(y=min_val_box, color='g', linestyle='--', label=f'Min Val: {min_val_box:.4f}')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Loss')
ax1.set_title('Box Loss')
ax1.legend()
ax1.grid(True, alpha=0.3)

ax2 = axes[0, 1]
ax2.plot(epochs, train_cls_loss, 'b-', label='Train Cls Loss', linewidth=2)
ax2.plot(epochs, val_cls_loss, 'r-', label='Val Cls Loss', linewidth=2)
ax2.axhline(y=min_val_cls, color='g', linestyle='--', label=f'Min Val: {min_val_cls:.4f}')
ax2.set_xlabel('Epoch')
ax2.set_ylabel('Loss')
ax2.set_title('Classification Loss')
ax2.legend()
ax2.grid(True, alpha=0.3)

ax3 = axes[1, 0]
ax3.plot(epochs, train_dfl_loss, 'b-', label='Train DFL Loss', linewidth=2)
ax3.plot(epochs, val_dfl_loss, 'r-', label='Val DFL Loss', linewidth=2)
ax3.axhline(y=min_val_dfl, color='g', linestyle='--', label=f'Min Val: {min_val_dfl:.4f}')
ax3.set_xlabel('Epoch')
ax3.set_ylabel('Loss')
ax3.set_title('DFL Loss')
ax3.legend()
ax3.grid(True, alpha=0.3)

ax4 = axes[1, 1]
ax4.plot(epochs, train_total_loss, 'b-', label='Train Total Loss', linewidth=2)
ax4.plot(epochs, val_total_loss, 'r-', label='Val Total Loss', linewidth=2)
ax4.axhline(y=min_val_total, color='g', linestyle='--', label=f'Min Val: {min_val_total:.4f}')
ax4.set_xlabel('Epoch')
ax4.set_ylabel('Loss')
ax4.set_title('Total Loss')
ax4.legend()
ax4.grid(True, alpha=0.3)

plt.suptitle('YOLOv8m Training Loss Curves', fontsize=14, fontweight='bold')
plt.tight_layout()

output_path = Path(__file__).parent / 'loss_curve.png'
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"\nLoss curve saved to: {output_path}")

print("\nDone!")
