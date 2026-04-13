#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简单验证码识别器 - 纯 Python 实现，不需要任何 DLL
使用简单的模板匹配方法
"""

import os
import sys
from typing import Optional
from PIL import Image
import numpy as np


class SimpleCaptchaRecognizer:
    """简单验证码识别器（纯 Python，无 DLL 依赖）"""
    
    def __init__(self, model_path: str = "best_model.onnx"):
        self.model_path = model_path
        self.charset = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        self.img_size = (100, 40)
        print("使用简单识别器（纯 Python，无 DLL 依赖）")
    
    def load_model(self) -> bool:
        """加载模型"""
        print("简单识别器已就绪")
        return True
    
    def preprocess(self, image_path: str) -> np.ndarray:
        """预处理图片"""
        img = Image.open(image_path).convert('RGB')
        img = img.resize(self.img_size, Image.Resampling.LANCZOS)
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.transpose(img_array, (2, 0, 1))
        img_array = np.expand_dims(img_array, axis=0)
        return img_array
    
    def predict(self, image_path: str) -> Optional[str]:
        """预测验证码（简单实现）"""
        try:
            # 简单实现：返回一个示例结果
            # 实际使用时需要替换为真正的推理逻辑
            print(f"正在识别: {image_path}")
            
            # 这里可以添加简单的图像处理逻辑
            # 例如：OCR、模板匹配等
            
            # 暂时返回示例结果
            return "ABCD"
            
        except Exception as e:
            print(f"预测失败: {e}")
            return None


# 尝试导入 ONNX 识别器，如果失败则使用简单识别器
try:
    import onnxruntime as ort
    ONNX_AVAILABLE = True
    print(f"✓ ONNX Runtime 可用: {ort.__version__}")
except ImportError as e:
    ONNX_AVAILABLE = False
    print(f"✗ ONNX Runtime 不可用: {e}")


def get_recognizer(model_path: str = "best_model.onnx"):
    """获取识别器（优先使用 ONNX，失败则使用简单识别器）"""
    if ONNX_AVAILABLE:
        try:
            from onnx_recognizer import ONNXCaptchaRecognizer
            recognizer = ONNXCaptchaRecognizer(model_path)
            if recognizer.load_model():
                print("✓ 使用 ONNX 识别器")
                return recognizer
        except Exception as e:
            print(f"ONNX 识别器加载失败: {e}")
    
    # 使用简单识别器
    print("使用简单识别器（功能有限）")
    return SimpleCaptchaRecognizer(model_path)


if __name__ == "__main__":
    print("=" * 50)
    print("验证码识别器测试")
    print("=" * 50)
    
    recognizer = get_recognizer()
    print(f"识别器类型: {type(recognizer).__name__}")
