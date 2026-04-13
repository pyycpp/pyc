#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试数据生成脚本
用于生成测试数据以验证 prepare_dataset.py 的功能
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import random


def generate_test_data(num_samples=20):
    """
    生成测试数据

    Args:
        num_samples: 生成的样本数量
    """
    work_dir = Path(__file__).parent
    screenshots_dir = work_dir / "screenshots"
    labels_dir = work_dir / "labels"

    # 确保目录存在
    screenshots_dir.mkdir(exist_ok=True)
    labels_dir.mkdir(exist_ok=True)

    # 字符集
    charset = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

    # 生成测试数据
    for i in range(num_samples):
        # 生成随机验证码（4-6个字符）
        length = random.randint(4, 6)
        captcha = ''.join(random.choice(charset) for _ in range(length))

        # 创建图片（120x40 像素）
        img = Image.new('RGB', (120, 40), color='white')
        draw = ImageDraw.Draw(img)

        # 尝试使用系统字体
        try:
            # Windows 系统字体
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            # 如果找不到字体，使用默认字体
            font = ImageFont.load_default()

        # 绘制验证码文本
        text_width = len(captcha) * 20
        x = (120 - text_width) // 2
        draw.text((x, 8), captcha, fill='black', font=font)

        # 添加一些干扰线
        for _ in range(3):
            x1 = random.randint(0, 120)
            y1 = random.randint(0, 40)
            x2 = random.randint(0, 120)
            y2 = random.randint(0, 40)
            draw.line([(x1, y1), (x2, y2)], fill='gray', width=1)

        # 保存图片
        img_path = screenshots_dir / f"captcha_{i+1:04d}.png"
        img.save(img_path)

        # 保存标注
        label_path = labels_dir / f"captcha_{i+1:04d}.txt"
        with open(label_path, 'w', encoding='utf-8') as f:
            f.write(captcha)

        print(f"生成: {img_path.name} -> {captcha}")

    print(f"\n成功生成 {num_samples} 条测试数据！")
    print(f"图片目录: {screenshots_dir}")
    print(f"标注目录: {labels_dir}")


if __name__ == "__main__":
    generate_test_data(20)
