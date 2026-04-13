#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证码识别推理脚本
使用训练好的 YOLOv8m 模型进行验证码识别
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple, Optional
import argparse

from ultralytics import YOLO
import cv2
import numpy as np


class CaptchaRecognizer:
    """验证码识别器"""
    
    def __init__(self, model_path: str = "best_model.pt"):
        """
        初始化识别器
        
        Args:
            model_path: 模型文件路径
        """
        self.model_path = model_path
        self.model = None
        self.class_to_char = self._build_class_mapping()
        
    def _build_class_mapping(self) -> dict:
        """
        构建类别索引到字符的映射
        
        Returns:
            类别索引到字符的字典
        """
        mapping = {}
        
        # 0-9: 类别 0-9
        for i in range(10):
            mapping[i] = str(i)
        
        # A-Z: 类别 10-35
        for i in range(26):
            mapping[10 + i] = chr(ord('A') + i)
        
        # a-z: 类别 36-61
        for i in range(26):
            mapping[36 + i] = chr(ord('a') + i)
        
        return mapping
    
    def load_model(self) -> bool:
        """
        加载模型
        
        Returns:
            是否加载成功
        """
        try:
            if not os.path.exists(self.model_path):
                print(f"错误: 模型文件不存在: {self.model_path}")
                return False
            
            print(f"正在加载模型: {self.model_path}")
            self.model = YOLO(self.model_path)
            print("模型加载成功!")
            return True
            
        except Exception as e:
            print(f"加载模型失败: {str(e)}")
            return False
    
    def predict_single(self, image_path: str, verbose: bool = True) -> Optional[Tuple[str, List[Tuple[str, float]]]]:
        """
        识别单张图片
        
        Args:
            image_path: 图片路径
            verbose: 是否输出详细信息
            
        Returns:
            (完整验证码, [(字符, 置信度), ...]) 或 None
        """
        try:
            if not os.path.exists(image_path):
                print(f"错误: 图片文件不存在: {image_path}")
                return None
            
            # 进行预测
            results = self.model(image_path, verbose=False)
            
            if not results or len(results) == 0:
                if verbose:
                    print(f"未检测到任何字符: {image_path}")
                return None
            
            # 获取检测结果
            result = results[0]
            boxes = result.boxes
            
            if boxes is None or len(boxes) == 0:
                if verbose:
                    print(f"未检测到任何字符: {image_path}")
                return None
            
            # 提取检测框信息
            detections = []
            for box in boxes:
                # 获取边界框坐标
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                x_center = (x1 + x2) / 2  # 使用中心点 x 坐标排序
                
                # 获取类别和置信度
                class_id = int(box.cls[0].cpu().numpy())
                confidence = float(box.conf[0].cpu().numpy())
                
                # 转换类别为字符
                char = self.class_to_char.get(class_id, '?')
                
                detections.append({
                    'x_center': x_center,
                    'char': char,
                    'confidence': confidence,
                    'bbox': (x1, y1, x2, y2)
                })
            
            # 按 x 坐标排序
            detections.sort(key=lambda x: x['x_center'])
            
            # 拼接验证码
            captcha = ''.join([d['char'] for d in detections])
            char_confidences = [(d['char'], d['confidence']) for d in detections]
            
            if verbose:
                print(f"\n图片: {image_path}")
                print(f"识别结果: {captcha}")
                print(f"字符详情:")
                for i, (char, conf) in enumerate(char_confidences, 1):
                    print(f"  位置 {i}: '{char}' (置信度: {conf:.4f})")
                print(f"平均置信度: {np.mean([c[1] for c in char_confidences]):.4f}")
            
            return captcha, char_confidences
            
        except Exception as e:
            print(f"识别失败 {image_path}: {str(e)}")
            return None
    
    def predict_batch(self, directory: str, output_file: Optional[str] = None) -> List[Tuple[str, str, float]]:
        """
        批量识别目录下的所有图片
        
        Args:
            directory: 图片目录路径
            output_file: 输出文件路径(可选)
            
        Returns:
            [(图片路径, 验证码, 平均置信度), ...]
        """
        if not os.path.exists(directory):
            print(f"错误: 目录不存在: {directory}")
            return []
        
        # 支持的图片格式
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        
        # 获取所有图片文件
        image_files = []
        for file in os.listdir(directory):
            if Path(file).suffix.lower() in image_extensions:
                image_files.append(os.path.join(directory, file))
        
        if not image_files:
            print(f"目录中没有找到图片文件: {directory}")
            return []
        
        print(f"\n找到 {len(image_files)} 张图片，开始批量识别...\n")
        print("=" * 80)
        
        results = []
        success_count = 0
        fail_count = 0
        
        for i, image_path in enumerate(image_files, 1):
            print(f"\n[{i}/{len(image_files)}] 处理: {os.path.basename(image_path)}")
            
            result = self.predict_single(image_path, verbose=True)
            
            if result:
                captcha, char_confidences = result
                avg_confidence = np.mean([c[1] for c in char_confidences])
                results.append((image_path, captcha, avg_confidence))
                success_count += 1
            else:
                fail_count += 1
        
        print("\n" + "=" * 80)
        print(f"\n批量识别完成!")
        print(f"成功: {success_count} 张")
        print(f"失败: {fail_count} 张")
        
        # 保存到文件
        if output_file and results:
            self._save_results(results, output_file)
        
        return results
    
    def _save_results(self, results: List[Tuple[str, str, float]], output_file: str):
        """
        保存识别结果到文件
        
        Args:
            results: 识别结果列表
            output_file: 输出文件路径
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("图片路径,验证码,平均置信度\n")
                for image_path, captcha, confidence in results:
                    f.write(f"{image_path},{captcha},{confidence:.4f}\n")
            print(f"\n结果已保存到: {output_file}")
        except Exception as e:
            print(f"保存结果失败: {str(e)}")
    
    def predict_with_visualization(self, image_path: str, output_path: Optional[str] = None) -> Optional[str]:
        """
        识别图片并可视化结果
        
        Args:
            image_path: 图片路径
            output_path: 输出图片路径(可选)
            
        Returns:
            识别出的验证码
        """
        result = self.predict_single(image_path, verbose=False)
        
        if not result:
            return None
        
        captcha, char_confidences = result
        
        # 读取图片
        image = cv2.imread(image_path)
        if image is None:
            print(f"无法读取图片: {image_path}")
            return None
        
        # 获取检测结果用于绘制
        results = self.model(image_path, verbose=False)
        boxes = results[0].boxes
        
        # 绘制检测框
        for i, box in enumerate(boxes):
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
            
            class_id = int(box.cls[0].cpu().numpy())
            confidence = float(box.conf[0].cpu().numpy())
            char = self.class_to_char.get(class_id, '?')
            
            # 绘制边界框
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # 绘制标签
            label = f"{char} {confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(image, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), (0, 255, 0), -1)
            cv2.putText(image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # 在图片顶部显示完整验证码
        captcha_text = f"Captcha: {captcha}"
        cv2.putText(image, captcha_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        # 保存或显示结果
        if output_path:
            cv2.imwrite(output_path, image)
            print(f"可视化结果已保存到: {output_path}")
        else:
            # 显示结果
            cv2.imshow('Captcha Recognition', image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        
        return captcha


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='验证码识别推理脚本')
    parser.add_argument('--model', type=str, 
                       default='runs/detect/train/weights/best.pt',
                       help='模型文件路径 (默认: runs/detect/train/weights/best.pt)')
    parser.add_argument('--image', type=str, 
                       help='单张图片路径')
    parser.add_argument('--dir', type=str, 
                       help='批量识别目录路径')
    parser.add_argument('--output', type=str, 
                       help='输出文件路径(用于批量识别)')
    parser.add_argument('--visualize', action='store_true',
                       help='可视化识别结果')
    
    args = parser.parse_args()
    
    # 创建识别器
    recognizer = CaptchaRecognizer(args.model)
    
    # 加载模型
    if not recognizer.load_model():
        sys.exit(1)
    
    # 单张图片识别
    if args.image:
        if args.visualize:
            output_path = args.output if args.output else "result_visualization.jpg"
            recognizer.predict_with_visualization(args.image, output_path)
        else:
            recognizer.predict_single(args.image, verbose=True)
    
    # 批量识别
    elif args.dir:
        recognizer.predict_batch(args.dir, args.output)
    
    else:
        print("请指定 --image 或 --dir 参数")
        print("\n使用示例:")
        print("  单张图片识别:")
        print("    python predict.py --image captcha.jpg")
        print("  批量识别:")
        print("    python predict.py --dir ./captchas --output results.csv")
        print("  可视化识别:")
        print("    python predict.py --image captcha.jpg --visualize")
        sys.exit(1)


if __name__ == '__main__':
    main()
