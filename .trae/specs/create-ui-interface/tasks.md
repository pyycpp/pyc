# Tasks

## 阶段一：主界面框架搭建
- [x] Task 1: 创建炫酷主窗口应用程序
  - [x] SubTask 1.1: 创建 captcha_tool.py 主程序文件
  - [x] SubTask 1.2: 实现毛玻璃/半透明窗口效果
  - [x] SubTask 1.3: 设计渐变色背景和圆角阴影
  - [x] SubTask 1.4: 实现窗口启动/关闭动画效果
  - [x] SubTask 1.5: 创建主界面布局（截图按钮、状态显示、历史记录入口）

## 阶段二：模型加载与识别核心
- [x] Task 2: 集成AI模型识别功能
  - [x] SubTask 2.1: 实现模型加载功能（best_model.pt）
  - [x] SubTask 2.2: 复用 predict.py 的识别逻辑
  - [x] SubTask 2.3: 实现图片到验证码的识别流程
  - [x] SubTask 2.4: 添加识别加载动画效果

## 阶段三：截图功能实现
- [x] Task 3: 实现截图框选功能
  - [x] SubTask 3.1: 创建全屏截图遮罩窗口
  - [x] SubTask 3.2: 实现鼠标拖动框选区域
  - [x] SubTask 3.3: 添加框选区域高亮动画效果
  - [x] SubTask 3.4: 实现截图区域裁剪和保存
  - [x] SubTask 3.5: 添加ESC取消截图功能

## 阶段四：自动输入功能
- [x] Task 4: 实现自动输入到当前窗口
  - [x] SubTask 4.1: 使用 pyautogui 或 keyboard 库实现模拟键盘输入
  - [x] SubTask 4.2: 实现识别完成后自动输入
  - [x] SubTask 4.3: 添加输入成功提示动画
  - [x] SubTask 4.4: 处理输入失败情况（如无活动窗口）

## 阶段五：历史记录功能
- [x] Task 5: 实现历史记录功能
  - [x] SubTask 5.1: 创建历史记录数据结构
  - [x] SubTask 5.2: 实现历史记录保存到本地JSON文件
  - [x] SubTask 5.3: 创建历史记录弹窗界面
  - [x] SubTask 5.4: 显示时间、缩略图、识别结果
  - [x] SubTask 5.5: 实现点击复制功能

## 阶段六：设置功能
- [x] Task 6: 实现设置功能
  - [x] SubTask 6.1: 创建设置弹窗界面
  - [x] SubTask 6.2: 实现快捷键设置（全局热键）
  - [x] SubTask 6.3: 实现自动输入开关设置
  - [x] SubTask 6.4: 实现模型路径设置
  - [x] SubTask 6.5: 实现配置保存和加载

## 阶段七：炫酷视觉效果
- [x] Task 7: 添加炫酷视觉效果
  - [x] SubTask 7.1: 实现按钮悬停动画效果
  - [x] SubTask 7.2: 实现识别成功动画效果（粒子/光效）
  - [x] SubTask 7.3: 实现加载状态旋转动画
  - [x] SubTask 7.4: 添加状态提示Toast动画

## 阶段八：全局快捷键与托盘
- [x] Task 8: 实现全局快捷键和系统托盘
  - [x] SubTask 8.1: 注册全局快捷键（如 F1 或 Ctrl+Shift+A）
  - [x] SubTask 8.2: 实现系统托盘图标
  - [x] SubTask 8.3: 托盘菜单（显示/隐藏、退出）
  - [x] SubTask 8.4: 最小化到托盘功能

## 阶段九：测试与优化
- [x] Task 9: 测试和优化
  - [x] SubTask 9.1: 测试完整识别流程
  - [x] SubTask 9.2: 测试自动输入功能
  - [x] SubTask 9.3: 测试全局快捷键
  - [x] SubTask 9.4: 创建 run_captcha_tool.bat 启动脚本
  - [x] SubTask 9.5: 性能优化和内存管理

# Task Dependencies
- [Task 2] 依赖 [Task 1]（需要主界面）
- [Task 3] 依赖 [Task 1] 和 [Task 2]（截图后需要识别）
- [Task 4] 依赖 [Task 2] 和 [Task 3]（识别后才能输入）
- [Task 5] 依赖 [Task 1] 和 [Task 2]（需要保存识别记录）
- [Task 6] 依赖 [Task 1]（需要主界面）
- [Task 7] 依赖 [Task 1]（需要主界面）
- [Task 8] 依赖 [Task 1]（需要主界面）
- [Task 9] 依赖 [Task 1-8]（需要所有功能完成）

# 并行任务说明
- Task 5、Task 6、Task 7、Task 8 可以在 Task 1-4 完成后并行开发
