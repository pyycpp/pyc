#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ONNX 验证码识别器 - 使用 Ultralytics 兼容的后处理
"""

import os
import sys
import numpy as np
from PIL import Image
from typing import Optional, List, Tuple

try:
    import onnxruntime as ort
    ONNX_AVAILABLE = True
    print(f"✓ ONNX Runtime 加载成功: {ort.__version__}")
except ImportError as e:
    ONNX_AVAILABLE = False
    print(f"✗ ONNX Runtime 导入失败: {e}")


class ONNXCaptchaRecognizer:
    """ONNX YOLO 验证码识别器"""
    
    def __init__(self, model_path: str = "best_model.onnx"):
        self.model_path = model_path
        self.session = None
        self.input_name = None
        self.output_names = None
        
        # 类别到字符的映射（与 predict.py 一致）
        self.class_to_char = {}
        for i in range(10):
            self.class_to_char[i] = str(i)
        for i in range(26):
            self.class_to_char[10 + i] = chr(ord('A') + i)
        for i in range(26):
            self.class_to_char[36 + i] = chr(ord('a') + i)
        
        # 输入尺寸
        self.img_size = 640
        
        # 置信度阈值
        self.conf_thres = 0.25
        self.iou_thres = 0.45
    
    def load_model(self) -> bool:
        """加载 ONNX 模型"""
        if not ONNX_AVAILABLE:
            print("ONNX Runtime 不可用")
            return False
        
        if not os.path.exists(self.model_path):
            print(f"模型文件不存在: {self.model_path}")
            return False
        
        try:
            providers = ['CPUExecutionProvider']
            self.session = ort.InferenceSession(self.model_path, providers=providers)
            
            self.input_name = self.session.get_inputs()[0].name
            self.output_names = [out.name for out in self.session.get_outputs()]
            
            # 获取输入尺寸
            input_shape = self.session.get_inputs()[0].shape
            if len(input_shape) >= 3 and input_shape[2] is not None:
                self.img_size = input_shape[2]
            
            print(f"ONNX 模型加载成功: {self.model_path} (输入: {self.img_size}x{self.img_size})")
            return True
        except Exception as e:
            print(f"加载模型失败: {e}")
            return False
    
    def letterbox(self, img: Image.Image, new_shape: int = 640, color: Tuple = (114, 114, 114)):
        """保持宽高比的缩放（与 YOLO 一致）"""
        shape = img.size[::-1]  # (height, width)
        r = min(new_shape / shape[0], new_shape / shape[1])
        
        new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
        dw, dh = new_shape - new_unpad[0], new_shape - new_unpad[1]
        
        dw //= 2
        dh //= 2
        
        if shape != new_unpad:
            img = np.array(img.resize((new_unpad[0], new_unpad[1]), Image.Resampling.LANCZOS))
        
        top, bottom = dh, dh
        left, right = dw, dw
        
        img = np.array(img)
        canvas = np.full((new_shape, new_shape, 3), color, dtype=img.dtype)
        canvas[top:top+new_unpad[1], left:left+new_unpad[0]] = img
        
        return canvas, r, (dw, dh)
    
    def preprocess(self, image_path: str):
        """预处理图片"""
        img = Image.open(image_path).convert('RGB')
        img_array = np.array(img)
        
        canvas, ratio, pad = self.letterbox(img, self.img_size)
        
        # 转换为 float 并归一化
        img_float = canvas.astype(np.float32) / 255.0
        
        # HWC -> CHW
        img_chw = np.transpose(img_float, (2, 0, 1))
        
        # 添加 batch 维度
        img_batch = np.expand_dims(img_chw, axis=0)
        
        return img_batch, ratio, pad
    
    def postprocess(self, output: np.ndarray, ratio: float, pad: Tuple, orig_shape: Tuple):
        """
        后处理 YOLO 输出
        output shape: (1, num_classes + 4, num_detections)
        对于验证码检测: (1, 66, 8400) 其中 66 = 4(xywh) + 62(4+58?)
        """
        # 获取预测结果
        preds = output[0].T  # (num_detections, 4+num_classes)
        
        # 分离边界框和类别概率
        xywh = preds[:, :4]  # center_x, center_y, width, height
        scores = preds[:, 4:]  # class probabilities
        
        # 计算每个检测框的最大类别分数
        max_scores = np.max(scores, axis=1)
        max_class_ids = np.argmax(scores, axis=1)
        
        # 过滤低置信度的检测框
        mask = max_scores > self.conf_thres
        
        if not mask.any():
            return []
        
        boxes = xywh[mask]
        confidences = max_scores[mask]
        class_ids = max_class_ids[mask]
        
        # 坐标转换：从 letterbox 坐标系转换回原图坐标系
        boxes[:, 0] = (boxes[:, 0] - pad[0]) / ratio  # x_center
        boxes[:, 1] = (boxes[:, 1] - pad[1]) / ratio  # y_center
        boxes[:, 2] /= ratio  # width
        boxes[:, 3] /= ratio  # height
        
        # 转换为 xyxy 格式
        x1 = boxes[:, 0] - boxes[:, 2] / 2
        y1 = boxes[:, 1] - boxes[:, 3] / 2
        x2 = boxes[:, 0] + boxes[:, 2] / 2
        y2 = boxes[:, 1] + boxes[:, 3] / 2
        
        # NMS
        indices = self._nms(x1, y1, x2, y2, confidences)
        
        results = []
        for idx in indices:
            results.append({
                'x_center': (x1[idx] + x2[idx]) / 2,
                'char': self.class_to_char.get(int(class_ids[idx]), '?'),
                'confidence': float(confidences[idx]),
                'bbox': (float(x1[idx]), float(y1[idx]), float(x2[idx]), float(y2[idx]))
            })
        
        # 按 x 坐标排序
        results.sort(key=lambda x: x['x_center'])
        
        return results
    
    def _nms(self, x1, y1, x2, y2, scores):
        """非极大值抑制"""
        areas = (x2 - x1) * (y2 - y1)
        order = scores.argsort()[::-1]
        
        keep = []
        while len(order) > 0:
            i = order[0]
            keep.append(i)
            
            if len(order) == 1:
                break
            
            xx1 = np.maximum(x1[i], x1[order[1:]])
            yy1 = np.maximum(y1[i], y1[order[1:]])
            xx2 = np.minimum(x2[i], x2[order[1:]])
            yy2 = np.minimum(y2[i], y2[order[1:]])
            
            inter = np.maximum(0, xx2 - xx1) * np.maximum(0, yy2 - yy1)
            iou = inter / (areas[i] + areas[order[1:]] - inter)
            
            inds = np.where(iou <= self.iou_thres)[0]
            order = order[inds + 1]
        
        return keep
    
    def predict(self, image_path: str) -> Optional[str]:
        """预测验证码"""
        if self.session is None:
            return None
        
        try:
            input_tensor, ratio, pad = self.preprocess(image_path)
            
            outputs = self.session.run(self.output_names, {self.input_name: input_tensor})
            
            orig_img = Image.open(image_path)
            orig_shape = orig_img.size[::-1]  # (h, w)
            
            detections = self.postprocess(outputs[0], ratio, pad, orig_shape)
            
            if not detections:
                return ""
            
            captcha = ''.join([d['char'] for d in detections])
            
            return captcha
            
        except Exception as e:
            print(f"预测失败: {e}")
            import traceback
            traceback.print_exc()
            return None


if __name__ == "__main__":
    print("=" * 60)
    print("ONNX YOLO 验证码识别器测试")
    print("=" * 60)
    
    recognizer = ONNXCaptchaRecognizer("best_model.onnx")
    if recognizer.load_model():
        test_image = "screenshots/captcha_0001.png"
        if os.path.exists(test_image):
            result = recognizer.predict(test_image)
            print(f"\n识别结果: '{result}'")
        else:
            print("测试图片不存在")
