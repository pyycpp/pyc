#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证码识别工具启动器"""

import sys
import os

# 切换到脚本所在目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("验证码识别工具启动器")
print("=" * 60)

# 导入主程序
try:
    print("\n[1/3] 导入模块...")
    from captcha_tool import main
    print("      成功!")
except Exception as e:
    print(f"      失败: {e}")
    import traceback
    traceback.print_exc()
    input("\n按回车键退出...")
    sys.exit(1)

# 运行主程序
try:
    print("\n[2/3] 启动程序...")
    main()
except Exception as e:
    print(f"\n程序错误: {e}")
    import traceback
    traceback.print_exc()
    input("\n按回车键退出...")
    sys.exit(1)
