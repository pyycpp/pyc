#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化的测试数据生成脚本
"""

from PIL import Image, ImageDraw
from pathlib import Path
import random


def generate_test_data(num_samples=10):
    """生成简单的测试数据"""
    work_dir = Path(__file__).parent
    screenshots_dir = work_dir / "screenshots"
    labels_dir = work_dir / "labels"

    screenshots_dir.mkdir(exist_ok=True)
    labels_dir.mkdir(exist_ok=True)

    # 字符集
    charset = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

    for i in range(num_samples):
        # 生成随机验证码（4-6个字符）
        length = random.randint(4, 6)
        captcha = ''.join(random.choice(charset) for _ in range(length))

        # 创建图片（120x40 像素）
        img = Image.new('RGB', (120, 40), color='white')
        draw = ImageDraw.Draw(img)

        # 绘制简单的矩形框表示字符位置
        char_width = 120 / length
        for j in range(length):
            x1 = int(j * char_width + 5)
            y1 = 5
            x2 = int((j + 1) * char_width - 5)
            y2 = 35
            draw.rectangle([x1, y1, x2, y2], outline='black', width=1)

        # 保存图片
        img_path = screenshots_dir / f"captcha_{i+1:04d}.png"
        img.save(img_path)

        # 保存标注
        label_path = labels_dir / f"captcha_{i+1:04d}.txt"
        with open(label_path, 'w', encoding='utf-8') as f:
            f.write(captcha)

        print(f"生成: {img_path.name} -> {captcha}")

    print(f"\n成功生成 {num_samples} 条测试数据！")


if __name__ == "__main__":
    generate_test_data(10)
