#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证码数据集准备脚本
功能：将标注好的验证码数据转换为 YOLO 格式
"""

import os
import shutil
import random
from pathlib import Path
from typing import List, Tuple, Dict
import yaml


class CaptchaDatasetPreparer:
    """验证码数据集准备器"""

    def __init__(self, work_dir: str = None):
        """
        初始化数据集准备器

        Args:
            work_dir: 工作目录，默认为脚本所在目录
        """
        self.work_dir = Path(work_dir) if work_dir else Path(__file__).parent
        self.screenshots_dir = self.work_dir / "screenshots"
        self.labels_dir = self.work_dir / "labels"
        self.dataset_dir = self.work_dir / "dataset"

        # 定义字符集（62个类别）
        self.charset = self._build_charset()
        self.char_to_index = {char: idx for idx, char in enumerate(self.charset)}

        # 数据集划分比例
        self.train_ratio = 0.8
        self.val_ratio = 0.1
        self.test_ratio = 0.1

    def _build_charset(self) -> List[str]:
        """
        构建字符集
        顺序：数字(0-9) + 大写字母(A-Z) + 小写字母(a-z)
        共62个字符
        """
        charset = []
        # 数字 0-9
        charset.extend([str(i) for i in range(10)])
        # 大写字母 A-Z
        charset.extend([chr(i) for i in range(ord('A'), ord('Z') + 1)])
        # 小写字母 a-z
        charset.extend([chr(i) for i in range(ord('a'), ord('z') + 1)])
        return charset

    def create_directory_structure(self):
        """
        创建 YOLO 格式的数据集目录结构
        dataset/
          - images/
            - train/
            - val/
            - test/
          - labels/
            - train/
            - val/
            - test/
        """
        print("创建数据集目录结构...")

        # 需要创建的子目录
        subdirs = [
            "images/train", "images/val", "images/test",
            "labels/train", "labels/val", "labels/test"
        ]

        for subdir in subdirs:
            dir_path = self.dataset_dir / subdir
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"  创建目录: {dir_path.relative_to(self.work_dir)}")

        print("目录结构创建完成！")

    def load_data(self) -> List[Tuple[Path, str]]:
        """
        加载图片和对应的标注

        Returns:
            包含 (图片路径, 标注内容) 的列表
        """
        print("加载图片和标注数据...")

        data = []
        missing_labels = []
        invalid_labels = []

        # 支持的图片格式
        image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'}

        # 获取所有图片文件
        if not self.screenshots_dir.exists():
            raise FileNotFoundError(f"screenshots 目录不存在: {self.screenshots_dir}")

        image_files = sorted([
            f for f in self.screenshots_dir.iterdir()
            if f.suffix.lower() in image_extensions
        ])

        print(f"  找到 {len(image_files)} 张图片")

        for image_path in image_files:
            # 查找对应的标注文件
            label_path = self.labels_dir / f"{image_path.stem}.txt"

            if not label_path.exists():
                missing_labels.append(image_path.name)
                continue

            # 读取标注内容
            try:
                with open(label_path, 'r', encoding='utf-8') as f:
                    label = f.read().strip()

                # 验证标注内容
                if not label:
                    invalid_labels.append((image_path.name, "标注为空"))
                    continue

                # 检查所有字符是否在字符集中
                invalid_chars = [c for c in label if c not in self.char_to_index]
                if invalid_chars:
                    invalid_labels.append((
                        image_path.name,
                        f"包含无效字符: {invalid_chars}"
                    ))
                    continue

                data.append((image_path, label))

            except Exception as e:
                invalid_labels.append((image_path.name, str(e)))

        # 打印统计信息
        print(f"  成功加载: {len(data)} 条数据")
        if missing_labels:
            print(f"  缺少标注: {len(missing_labels)} 张图片")
            for name in missing_labels[:5]:
                print(f"    - {name}")
            if len(missing_labels) > 5:
                print(f"    ... 还有 {len(missing_labels) - 5} 张")

        if invalid_labels:
            print(f"  无效标注: {len(invalid_labels)} 张图片")
            for name, reason in invalid_labels[:5]:
                print(f"    - {name}: {reason}")
            if len(invalid_labels) > 5:
                print(f"    ... 还有 {len(invalid_labels) - 5} 张")

        return data

    def split_dataset(self, data: List[Tuple[Path, str]]) -> Dict[str, List[Tuple[Path, str]]]:
        """
        划分数据集为训练集、验证集、测试集

        Args:
            data: 数据列表

        Returns:
            包含 train, val, test 三个键的字典
        """
        print(f"划分数据集 (训练:{self.train_ratio*100}%, 验证:{self.val_ratio*100}%, 测试:{self.test_ratio*100}%)...")

        # 随机打乱数据
        random.seed(42)  # 设置随机种子以保证可重复性
        shuffled_data = data.copy()
        random.shuffle(shuffled_data)

        # 计算划分点
        total = len(shuffled_data)
        train_end = int(total * self.train_ratio)
        val_end = train_end + int(total * self.val_ratio)

        # 划分数据集
        splits = {
            'train': shuffled_data[:train_end],
            'val': shuffled_data[train_end:val_end],
            'test': shuffled_data[val_end:]
        }

        for split_name, split_data in splits.items():
            print(f"  {split_name}: {len(split_data)} 张图片")

        return splits

    def generate_yolo_annotation(self, label: str, img_width: int, img_height: int) -> str:
        """
        生成 YOLO 格式的标注

        假设验证码字符均匀分布，每个字符占图片宽度的 1/N
        标注格式：class x_center y_center width height（归一化坐标）

        Args:
            label: 验证码文本
            img_width: 图片宽度
            img_height: 图片高度

        Returns:
            YOLO 格式的标注字符串（多行）
        """
        num_chars = len(label)
        char_width = img_width / num_chars  # 每个字符的宽度

        # 字符高度占图片高度的 80%，上下各留 10% 的边距
        char_height = img_height * 0.8
        y_margin = img_height * 0.1

        annotations = []

        for i, char in enumerate(label):
            # 获取字符类别索引
            class_id = self.char_to_index[char]

            # 计算字符边界框（像素坐标）
            x_min = i * char_width
            x_max = (i + 1) * char_width
            y_min = y_margin
            y_max = y_margin + char_height

            # 转换为 YOLO 格式（归一化的中心坐标和宽高）
            x_center = (x_min + x_max) / 2 / img_width
            y_center = (y_min + y_max) / 2 / img_height
            width = (x_max - x_min) / img_width
            height = (y_max - y_min) / img_height

            # 格式化输出（保留6位小数）
            annotation = f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}"
            annotations.append(annotation)

        return '\n'.join(annotations)

    def copy_images_and_create_labels(self, splits: Dict[str, List[Tuple[Path, str]]]):
        """
        复制图片到对应目录并生成 YOLO 格式的标注文件

        Args:
            splits: 划分后的数据集字典
        """
        print("复制图片并生成标注文件...")

        from PIL import Image

        for split_name, split_data in splits.items():
            print(f"  处理 {split_name} 集 ({len(split_data)} 张图片)...")

            images_dir = self.dataset_dir / "images" / split_name
            labels_dir = self.dataset_dir / "labels" / split_name

            for idx, (image_path, label) in enumerate(split_data, 1):
                try:
                    # 读取图片获取尺寸
                    with Image.open(image_path) as img:
                        img_width, img_height = img.size

                    # 复制图片
                    dest_image = images_dir / image_path.name
                    shutil.copy2(image_path, dest_image)

                    # 生成 YOLO 格式标注
                    yolo_annotation = self.generate_yolo_annotation(
                        label, img_width, img_height
                    )

                    # 保存标注文件
                    label_filename = f"{image_path.stem}.txt"
                    dest_label = labels_dir / label_filename
                    with open(dest_label, 'w', encoding='utf-8') as f:
                        f.write(yolo_annotation)

                    # 显示进度
                    if idx % 100 == 0 or idx == len(split_data):
                        print(f"    进度: {idx}/{len(split_data)}")

                except Exception as e:
                    print(f"    错误: 处理 {image_path.name} 失败 - {e}")

        print("图片复制和标注生成完成！")

    def create_data_yaml(self):
        """
        创建 YOLO 训练配置文件 data.yaml
        """
        print("创建 data.yaml 配置文件...")

        # 使用绝对路径
        dataset_path = self.dataset_dir.absolute()

        data_config = {
            'path': str(dataset_path),
            'train': 'images/train',
            'val': 'images/val',
            'test': 'images/test',
            'nc': len(self.charset),  # 类别数量
            'names': self.charset  # 类别名称列表
        }

        yaml_path = self.dataset_dir / "data.yaml"
        with open(yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(data_config, f, default_flow_style=False, allow_unicode=True)

        print(f"  配置文件已保存: {yaml_path.relative_to(self.work_dir)}")
        print(f"  类别数量: {len(self.charset)}")
        print(f"  数据集路径: {dataset_path}")

    def print_summary(self, splits: Dict[str, List[Tuple[Path, str]]]):
        """
        打印数据集摘要信息

        Args:
            splits: 划分后的数据集字典
        """
        print("\n" + "=" * 60)
        print("数据集准备完成！")
        print("=" * 60)

        total = sum(len(data) for data in splits.values())
        print(f"总样本数: {total}")
        print(f"字符集大小: {len(self.charset)} 类")
        print(f"\n数据集划分:")
        for split_name, split_data in splits.items():
            percentage = len(split_data) / total * 100 if total > 0 else 0
            print(f"  {split_name:5s}: {len(split_data):4d} 张 ({percentage:.1f}%)")

        print(f"\n目录结构:")
        print(f"  {self.dataset_dir.relative_to(self.work_dir)}/")
        print(f"  ├── images/")
        print(f"  │   ├── train/  ({len(splits['train'])} 张)")
        print(f"  │   ├── val/    ({len(splits['val'])} 张)")
        print(f"  │   └── test/   ({len(splits['test'])} 张)")
        print(f"  ├── labels/")
        print(f"  │   ├── train/  ({len(splits['train'])} 个)")
        print(f"  │   ├── val/    ({len(splits['val'])} 个)")
        print(f"  │   └── test/   ({len(splits['test'])} 个)")
        print(f"  └── data.yaml")

        print(f"\n字符集 (前10个): {self.charset[:10]}")
        print(f"字符集 (后10个): {self.charset[-10:]}")

        print("\n" + "=" * 60)
        print("使用方法:")
        print("  训练模型: yolo train model=yolov8n.pt data=dataset/data.yaml epochs=100")
        print("=" * 60)

    def run(self):
        """
        运行完整的数据集准备流程
        """
        print("\n" + "=" * 60)
        print("验证码数据集准备工具")
        print("=" * 60)
        print(f"工作目录: {self.work_dir}")
        print(f"截图目录: {self.screenshots_dir}")
        print(f"标注目录: {self.labels_dir}")
        print(f"输出目录: {self.dataset_dir}")
        print("=" * 60 + "\n")

        try:
            # 1. 创建目录结构
            self.create_directory_structure()

            # 2. 加载数据
            data = self.load_data()

            if not data:
                print("\n错误: 没有找到有效的数据！")
                print("请确保:")
                print("  1. screenshots 文件夹中有验证码图片")
                print("  2. labels 文件夹中有对应的标注文件")
                print("  3. 标注文件内容只包含数字和字母")
                return False

            # 3. 划分数据集
            splits = self.split_dataset(data)

            # 4. 复制图片并生成标注
            self.copy_images_and_create_labels(splits)

            # 5. 创建配置文件
            self.create_data_yaml()

            # 6. 打印摘要
            self.print_summary(splits)

            return True

        except Exception as e:
            print(f"\n错误: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """主函数"""
    preparer = CaptchaDatasetPreparer()
    success = preparer.run()

    if not success:
        exit(1)


if __name__ == "__main__":
    main()
