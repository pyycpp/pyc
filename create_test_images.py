from PIL import Image
from pathlib import Path

# 创建简单的测试图片
screenshots_dir = Path("screenshots")
screenshots_dir.mkdir(exist_ok=True)

# 创建两张简单的测试图片
for i in [1, 2]:
    img = Image.new('RGB', (120, 40), color='white')
    img.save(screenshots_dir / f"captcha_{i:04d}.png")
    print(f"创建图片: captcha_{i:04d}.png")

print("完成！")
