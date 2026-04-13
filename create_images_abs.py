from PIL import Image
from pathlib import Path

# 使用绝对路径
base_dir = Path(r"c:\某个屎山王占的验证码专用ai")
screenshots_dir = base_dir / "screenshots"
screenshots_dir.mkdir(exist_ok=True)

# 创建两张简单的测试图片
for i in [1, 2]:
    img = Image.new('RGB', (120, 40), color='white')
    img_path = screenshots_dir / f"captcha_{i:04d}.png"
    img.save(img_path)
    print(f"创建图片: {img_path}")

print(f"完成！目录: {screenshots_dir}")
