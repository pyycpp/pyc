# GitHub 上传方案规范

## Why
用户希望将验证码识别 AI 项目上传到 GitHub 开源平台，以便进行代码托管、版本控制和协作开发。

## What Changes
- 创建 .gitignore 文件，排除不必要的文件（缓存、模型文件、数据集等）
- 初始化 Git 仓库
- 创建首次提交
- 指导用户在 GitHub 创建远程仓库
- 推送代码到 GitHub

## Impact
- 受影响的代码：无代码修改，仅添加配置文件
- 新增文件：.gitignore
- 需要用户操作：在 GitHub 网站创建仓库、配置 Git 用户信息

## ADDED Requirements

### Requirement: Git 忽略配置
系统应提供合适的 .gitignore 文件，排除以下类型的文件：
- Python 缓存文件（__pycache__/, *.pyc, *.pyo）
- 模型权重文件（*.pt, *.onnx, *.pth）- 这些文件通常很大，不适合直接上传到 GitHub
- 数据集文件（screenshots/, labels/, dataset/）- 大量图片和标签文件
- 训练输出文件（runs/）
- 日志文件（*.log, *.txt）
- 系统文件（.DS_Store, Thumbs.db）
- IDE 配置文件（.vscode/, .idea/）

### Requirement: Git 仓库初始化
系统应指导用户完成以下操作：
- 初始化本地 Git 仓库
- 配置 Git 用户名和邮箱（如未配置）
- 创建首次提交

### Requirement: GitHub 远程仓库创建
系统应指导用户完成以下操作：
- 在 GitHub 网站创建新仓库
- 选择合适的仓库设置（公开/私有、README、.gitignore、许可证）
- 获取远程仓库 URL

### Requirement: 代码推送
系统应指导用户完成以下操作：
- 添加远程仓库地址
- 推送代码到 GitHub
- 验证上传成功

## MODIFIED Requirements
无

## REMOVED Requirements
无
