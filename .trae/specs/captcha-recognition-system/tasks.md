# Tasks

## 阶段一：截图工具开发
- [x] Task 1: 创建验证码截图工具
  - [x] SubTask 1.1: 创建 Python 程序框架（使用 PyQt5）
  - [x] SubTask 1.2: 实现框选模式，用户拖动鼠标选择矩形区域
  - [x] SubTask 1.3: 实现全局鼠标点击监听
  - [x] SubTask 1.4: 实现点击后自动截取框选区域并保存
  - [x] SubTask 1.5: 添加截图计数显示（小窗口显示已截图数量）
  - [x] SubTask 1.6: 添加快捷键支持（ESC 退出，R 重新框选）

## 阶段二：标注工具开发
- [x] Task 2: 创建验证码标注工具
  - [x] SubTask 2.1: 创建标注工具 GUI 界面（使用 Tkinter）
  - [x] SubTask 2.2: 实现图片加载和显示功能（上方显示图片）
  - [x] SubTask 2.3: 实现输入框（中间位置，用于输入验证码）
  - [x] SubTask 2.4: 实现标注保存功能（保存到 txt 文件）
  - [x] SubTask 2.5: 实现导航按钮（上一张、下一张、跳过）
  - [x] SubTask 2.6: 实现进度显示（已标注/总数）
  - [x] SubTask 2.7: 实现进度保存和恢复功能

## 阶段三：数据集准备
- [x] Task 3: 创建数据集准备脚本
  - [x] SubTask 3.1: 创建数据集目录结构
  - [x] SubTask 3.2: 实现数据集划分脚本（训练集/验证集/测试集）
  - [x] SubTask 3.3: 生成 YOLO 格式标注文件
  - [x] SubTask 3.4: 创建数据集配置文件（data.yaml）

## 阶段四：模型训练
- [x] Task 4: 创建 YOLOv8m 训练脚本
  - [x] SubTask 4.1: 创建训练脚本，配置训练参数
  - [x] SubTask 4.2: 实现训练过程监控和日志记录
  - [x] SubTask 4.3: 实现模型评估和验证功能

## 阶段五：推理识别
- [x] Task 5: 创建验证码识别推理脚本
  - [x] SubTask 5.1: 创建单张图片识别脚本
  - [x] SubTask 5.2: 创建批量识别脚本
  - [x] SubTask 5.3: 添加识别结果输出和保存功能

## 阶段六：项目整合
- [x] Task 6: 创建项目配置
  - [x] SubTask 6.1: 创建 requirements.txt 依赖文件

# Task Dependencies
- [Task 2] 依赖 [Task 1]（需要先收集图片才能标注）
- [Task 3] 依赖 [Task 2]（需要标注完成才能准备数据集）
- [Task 4] 依赖 [Task 3]（需要数据集才能训练）
- [Task 5] 依赖 [Task 4]（需要训练好的模型才能推理）
- [Task 6] 可与 Task 5 并行
