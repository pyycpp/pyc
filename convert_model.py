#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模型转换脚本 - 将 PyTorch 模型转换为 ONNX 格式
这样就不需要 PyTorch DLL 了！
"""

import os
import sys

print("=" * 60)
print("验证码模型转换工具")
print("将 PyTorch (.pt) 模型转换为 ONNX (.onnx) 格式")
print("=" * 60)
print()

# 检查 PyTorch
try:
    import torch
    print(f"✓ PyTorch 版本: {torch.__version__}")
    PYTORCH_AVAILABLE = True
except ImportError:
    print("✗ PyTorch 未安装")
    print("  转换模型需要 PyTorch，但运行程序不需要！")
    print("  如果你已经有 ONNX 模型，可以直接使用。")
    PYTORCH_AVAILABLE = False

# 检查 ONNX
try:
    import onnx
    print(f"✓ ONNX 版本: {onnx.__version__}")
    ONNX_LIB_AVAILABLE = True
except ImportError:
    print("✗ ONNX 库未安装（可选）")
    ONNX_LIB_AVAILABLE = False

# 检查 ONNX Runtime
try:
    import onnxruntime as ort
    print(f"✓ ONNX Runtime 版本: {ort.__version__}")
    ONNX_RUNTIME_AVAILABLE = True
except ImportError:
    print("✗ ONNX Runtime 未安装")
    print("  请安装: pip install onnxruntime")
    ONNX_RUNTIME_AVAILABLE = False

print()

def convert_yolo_to_onnx(pt_model_path: str, onnx_model_path: str):
    """将 YOLO 模型转换为 ONNX"""
    if not PYTORCH_AVAILABLE:
        print("错误: 需要 PyTorch 才能转换模型")
        return False
    
    try:
        print(f"正在加载模型: {pt_model_path}")
        
        # 尝试使用 ultralytics 的导出功能
        try:
            from ultralytics import YOLO
            print("使用 Ultralytics YOLO 导出...")
            
            model = YOLO(pt_model_path)
            
            # 导出为 ONNX（不指定 output，会自动保存）
            export_path = model.export(
                format='onnx',
                imgsz=640,
                opset=12,
                simplify=True
            )
            
            # 重命名到目标位置
            import shutil
            if export_path != onnx_model_path:
                shutil.move(export_path, onnx_model_path)
                print(f"已重命名: {export_path} -> {onnx_model_path}")
            
            print(f"✓ 转换成功: {onnx_model_path}")
            return True
            
        except ImportError:
            print("Ultralytics 未安装，尝试手动转换...")
        
        # 手动转换方式
        print("加载 PyTorch 模型...")
        checkpoint = torch.load(pt_model_path, map_location='cpu', weights_only=False)
        
        if isinstance(checkpoint, dict):
            if 'model' in checkpoint:
                model = checkpoint['model']
            else:
                print("错误: 无法识别的模型格式")
                return False
        else:
            model = checkpoint
        
        model.eval()
        
        # 创建示例输入
        dummy_input = torch.randn(1, 3, 640, 640)
        
        print("导出为 ONNX 格式...")
        torch.onnx.export(
            model,
            dummy_input,
            onnx_model_path,
            input_names=['images'],
            output_names=['output'],
            dynamic_axes={
                'images': {0: 'batch_size'},
                'output': {0: 'batch_size'}
            },
            opset_version=12,
            do_constant_folding=True
        )
        
        print(f"✓ 转换成功: {onnx_model_path}")
        return True
        
    except Exception as e:
        print(f"✗ 转换失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_onnx_model(onnx_model_path: str):
    """验证 ONNX 模型"""
    if not ONNX_RUNTIME_AVAILABLE:
        print("跳过验证（ONNX Runtime 未安装）")
        return True
    
    try:
        print(f"验证模型: {onnx_model_path}")
        
        # 创建会话
        session = ort.InferenceSession(onnx_model_path, providers=['CPUExecutionProvider'])
        
        # 获取输入输出信息
        input_info = session.get_inputs()[0]
        output_info = session.get_outputs()[0]
        
        print(f"  输入: {input_info.name}, 形状: {input_info.shape}")
        print(f"  输出: {output_info.name}, 形状: {output_info.shape}")
        
        # 测试推理
        import numpy as np
        dummy_input = np.random.randn(1, 3, 640, 640).astype(np.float32)
        outputs = session.run(None, {input_info.name: dummy_input})
        
        print(f"✓ 模型验证成功")
        return True
        
    except Exception as e:
        print(f"✗ 模型验证失败: {e}")
        return False


def main():
    """主函数"""
    # 查找模型文件
    pt_model = None
    onnx_model = None
    
    # 检查常见的模型文件名
    possible_names = ['best_model', 'best', 'model', 'yolo_model']
    
    for name in possible_names:
        pt_path = f"{name}.pt"
        onnx_path = f"{name}.onnx"
        
        if os.path.exists(pt_path) and pt_model is None:
            pt_model = pt_path
            print(f"找到 PyTorch 模型: {pt_path}")
        
        if os.path.exists(onnx_path) and onnx_model is None:
            onnx_model = onnx_path
            print(f"找到 ONNX 模型: {onnx_path}")
    
    # 如果没找到，使用默认名称
    if pt_model is None:
        pt_model = "best_model.pt"
    if onnx_model is None:
        onnx_model = "best_model.onnx"
    
    print()
    print(f"PyTorch 模型: {pt_model}")
    print(f"ONNX 模型: {onnx_model}")
    print()
    
    # 检查是否需要转换
    if os.path.exists(onnx_model):
        print(f"ONNX 模型已存在: {onnx_model}")
        choice = input("是否重新转换？(y/N): ").strip().lower()
        if choice != 'y':
            print("跳过转换")
            verify_onnx_model(onnx_model)
            return
    
    # 检查源模型
    if not os.path.exists(pt_model):
        print(f"错误: 找不到 PyTorch 模型文件: {pt_model}")
        print()
        print("如果你已经有 ONNX 模型，请确保它在当前目录下。")
        return
    
    # 转换模型
    print()
    print("开始转换模型...")
    print("-" * 60)
    
    success = convert_yolo_to_onnx(pt_model, onnx_model)
    
    if success:
        print("-" * 60)
        print()
        verify_onnx_model(onnx_model)
        print()
        print("=" * 60)
        print("转换完成！")
        print(f"ONNX 模型已保存到: {onnx_model}")
        print()
        print("现在你可以运行验证码识别工具了，不再需要 PyTorch！")
        print("=" * 60)


if __name__ == "__main__":
    main()
