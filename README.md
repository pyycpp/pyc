# 验证码识别 AI 工具

一个基于深度学习的验证码自动识别工具，支持截图识别、AI 识别、自动输入等功能。

## 功能特性

- 🎯 **智能识别**：基于 YOLOv8 深度学习模型，高精度识别验证码
- 📸 **截图识别**：支持屏幕截图自动识别验证码
- ⌨️ **自动输入**：识别后自动输入验证码到目标位置
- 📋 **历史记录**：保存识别历史，方便查看和回溯
- 🎨 **炫酷界面**：现代化 UI 设计，流畅的动画效果
- 🔧 **系统托盘**：最小化到系统托盘，后台运行
- ⌨️ **全局快捷键**：支持自定义全局快捷键快速识别

## 技术栈

- **Python 3.8+**
- **PyQt5**：图形用户界面
- **YOLOv8 (Ultralytics)**：深度学习模型
- **PyTorch**：深度学习框架
- **Pillow**：图像处理
- **PyAutoGUI**：自动化操作

## 安装

### 1. 克隆仓库

```bash
git clone https://github.com/pyycpp/pyc.git
cd pyc
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 准备模型

将训练好的模型文件（`best_model.pt` 或 `best_model.onnx`）放在项目根目录。

## 使用方法

### 启动主程序

```bash
python captcha_tool.py
```

或使用批处理文件：

```bash
run_captcha_tool.bat
```

### 训练模型

```bash
python train.py
```

### 准备数据集

```bash
python prepare_dataset.py
```

### 标注工具

```bash
python label_tool.py
```

## 项目结构

```
pyc/
├── captcha_tool.py          # 主程序 - 验证码识别工具
├── train.py                 # 模型训练脚本
├── predict.py               # 预测脚本
├── prepare_dataset.py       # 数据集准备
├── label_tool.py            # 标注工具
├── screenshot_tool.py       # 截图工具
├── requirements.txt         # 依赖列表
├── data.yaml               # 数据集配置
├── best_model.pt           # 训练好的模型（需自行准备）
├── best_model.onnx         # ONNX 模型（需自行准备）
├── screenshots/            # 截图保存目录
├── labels/                 # 标签文件目录
├── dataset/                # 数据集目录
└── runs/                   # 训练输出目录
```

## 模型训练

### 1. 准备数据集

将验证码图片放在 `screenshots/` 目录，使用标注工具进行标注：

```bash
python label_tool.py
```

### 2. 准备训练数据

```bash
python prepare_dataset.py
```

### 3. 开始训练

```bash
python train.py
```

训练完成后，模型会保存在 `runs/detect/train/weights/` 目录。

## 依赖说明

- **PyQt5**：GUI 框架
- **Pillow**：图像处理库
- **ultralytics**：YOLOv8 深度学习框架
- **torch**：PyTorch 深度学习框架
- **torchvision**：计算机视觉工具包
- **pyautogui**：GUI 自动化
- **keyboard**：键盘事件监听
- **numpy**：数值计算库

## 注意事项

1. **模型文件**：由于模型文件较大，未包含在仓库中，需要自行训练或下载
2. **数据集**：数据集文件未上传到 GitHub，需要自行准备
3. **Python 版本**：建议使用 Python 3.8 或更高版本
4. **GPU 支持**：训练模型建议使用 GPU，推理可在 CPU 上运行

## 许可证

本项目采用 GPL v3 许可证。详见 [LICENSE](LICENSE) 文件。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

- GitHub: [@pyycpp](https://github.com/pyycpp)
- Email: 15210822354@163.com

## 致谢

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/)
- [PyTorch](https://pytorch.org/)
