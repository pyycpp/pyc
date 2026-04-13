"""
YOLOv8m 训练脚本
用于训练验证码识别模型
硬件配置：32GB内存、4GB显存
"""

import os
import sys
from pathlib import Path
from ultralytics import YOLO
import torch


def check_environment():
    """检查运行环境和依赖"""
    print("=" * 60)
    print("环境检查")
    print("=" * 60)
    
    print(f"Python 版本: {sys.version}")
    print(f"PyTorch 版本: {torch.__version__}")
    
    if torch.cuda.is_available():
        print(f"CUDA 可用: 是")
        print(f"CUDA 版本: {torch.version.cuda}")
        print(f"GPU 设备: {torch.cuda.get_device_name(0)}")
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"GPU 显存: {gpu_memory:.1f} GB")
    else:
        print("CUDA 可用: 否 (将使用 CPU 训练，速度较慢)")
    
    import ultralytics
    print(f"Ultralytics 版本: {ultralytics.__version__}")
    
    print("=" * 60)
    print()


def train_yolov8m():
    """YOLOv8m 训练主函数 - 针对4GB显存优化"""
    
    base_dir = Path(__file__).parent
    data_yaml = base_dir / "dataset" / "data.yaml"
    
    check_environment()
    
    if not data_yaml.exists():
        print(f"错误: 未找到数据配置文件 {data_yaml}")
        print("\n请先运行 prepare_dataset.py 准备数据集")
        return None
    
    print(f"✓ 数据配置文件: {data_yaml}")
    
    print("\n" + "=" * 60)
    print("开始训练 YOLOv8m 模型 (4GB显存优化配置)")
    print("=" * 60)
    print()
    
    print("正在加载 YOLOv8m 模型...")
    model = YOLO('yolov8m.pt')
    print("✓ 模型加载成功")
    print()
    
    training_args = {
        'data': str(data_yaml),
        'epochs': 100,
        'imgsz': 416,
        'batch': 8,
        'device': 0 if torch.cuda.is_available() else 'cpu',
        'workers': 4,
        'patience': 20,
        'save': True,
        'save_period': -1,
        'project': str(base_dir / 'runs' / 'detect'),
        'name': 'train',
        'exist_ok': True,
        'pretrained': True,
        'optimizer': 'auto',
        'verbose': True,
        'seed': 42,
        'deterministic': True,
        'single_cls': False,
        'rect': False,
        'cos_lr': False,
        'close_mosaic': 10,
        'resume': False,
        'amp': True,
        'fraction': 1.0,
        'profile': False,
        'freeze': None,
        'lr0': 0.001,
        'lrf': 0.01,
        'momentum': 0.937,
        'weight_decay': 0.0005,
        'warmup_epochs': 3.0,
        'warmup_momentum': 0.8,
        'warmup_bias_lr': 0.1,
        'box': 7.5,
        'cls': 0.5,
        'dfl': 1.5,
        'label_smoothing': 0.0,
        'nbs': 64,
        'hsv_h': 0.015,
        'hsv_s': 0.7,
        'hsv_v': 0.4,
        'degrees': 0.0,
        'translate': 0.1,
        'scale': 0.5,
        'shear': 0.0,
        'perspective': 0.0,
        'flipud': 0.0,
        'fliplr': 0.5,
        'mosaic': 1.0,
        'mixup': 0.0,
        'copy_paste': 0.0,
        'cache': False,
    }
    
    print("训练参数配置 (4GB显存优化):")
    print("-" * 60)
    print(f"  数据配置: {training_args['data']}")
    print(f"  训练轮数: {training_args['epochs']}")
    print(f"  批次大小: {training_args['batch']} (4GB显存优化)")
    print(f"  图像大小: {training_args['imgsz']} (降低以节省显存)")
    print(f"  设备: {training_args['device']}")
    print(f"  工作线程: {training_args['workers']}")
    print(f"  初始学习率: {training_args['lr0']}")
    print(f"  混合精度: {training_args['amp']}")
    print(f"  早停耐心: {training_args['patience']}")
    print(f"  保存路径: {training_args['project']}/{training_args['name']}")
    print("-" * 60)
    print()
    
    print("开始训练...")
    print("=" * 60)
    
    results = model.train(**training_args)
    
    print("\n" + "=" * 60)
    print("训练完成!")
    print("=" * 60)
    
    best_model_path = Path(training_args['project']) / training_args['name'] / 'weights' / 'best.pt'
    last_model_path = Path(training_args['project']) / training_args['name'] / 'weights' / 'last.pt'
    
    if best_model_path.exists():
        print(f"✓ 最佳模型: {best_model_path}")
    if last_model_path.exists():
        print(f"✓ 最后模型: {last_model_path}")
    
    if best_model_path.exists():
        print("\n验证模型性能...")
        best_model = YOLO(str(best_model_path))
        metrics = best_model.val(data=str(data_yaml))
        
        print("\n评估结果:")
        print("-" * 60)
        print(f"  mAP50: {metrics.box.map50:.4f}")
        print(f"  mAP50-95: {metrics.box.map:.4f}")
        print(f"  Precision: {metrics.box.mp:.4f}")
        print(f"  Recall: {metrics.box.mr:.4f}")
        print("-" * 60)
        
        return best_model
    
    return model


def main():
    """主函数"""
    try:
        model = train_yolov8m()
        
        if model is not None:
            print("\n" + "=" * 60)
            print("训练流程全部完成!")
            print("=" * 60)
            print("\n模型已保存到: runs/detect/train/weights/")
            print("  - best.pt: 验证集上表现最佳的模型")
            print("  - last.pt: 最后一轮训练的模型")
            print("\n使用方法:")
            print("  python predict.py --image captcha.png")
        
    except KeyboardInterrupt:
        print("\n\n训练被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n训练过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
