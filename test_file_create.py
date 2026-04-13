from pathlib import Path

# 使用绝对路径
base_dir = Path(r"c:\某个屎山王占的验证码专用ai")
screenshots_dir = base_dir / "screenshots"
screenshots_dir.mkdir(exist_ok=True)

# 创建一个简单的文本文件来测试
test_file = screenshots_dir / "test.txt"
test_file.write_text("test", encoding='utf-8')

print(f"文件是否创建: {test_file.exists()}")
print(f"目录内容: {list(screenshots_dir.iterdir())}")
