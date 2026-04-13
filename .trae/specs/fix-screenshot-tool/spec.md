# 修复截图工具 Spec

## Why
截图工具运行时没有输出，无法正常启动。需要诊断并修复 PyQt5 全屏窗口在 Windows 上的显示问题。

## What Changes
- 诊断 PyQt5 环境问题
- 修复全屏窗口显示问题
- 添加错误处理和日志输出
- 确保程序能正常启动并显示界面

## Impact
- Affected code: screenshot_tool.py

## ADDED Requirements

### Requirement: 截图工具诊断
系统应能诊断 PyQt5 环境并输出详细日志。

#### Scenario: 启动诊断
- **WHEN** 用户运行截图工具
- **THEN** 程序应输出启动日志到文件
- **THEN** 程序应显示全屏覆盖层

### Requirement: 全屏窗口修复
系统应正确显示全屏透明窗口用于框选。

#### Scenario: 框选模式
- **WHEN** 程序启动
- **THEN** 显示半透明全屏覆盖层
- **THEN** 鼠标变成十字形
- **WHEN** 用户拖动鼠标
- **THEN** 显示选择框

## MODIFIED Requirements
无

## REMOVED Requirements
无
