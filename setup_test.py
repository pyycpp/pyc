import os
from PIL import Image

# 创建文件夹
base_dir = r'c:\某个屎山王占的验证码专用ai'
screenshots_dir = os.path.join(base_dir, 'screenshots')
labels_dir = os.path.join(base_dir, 'labels')

print(f'创建文件夹: {screenshots_dir}')
os.makedirs(screenshots_dir, exist_ok=True)
print(f'创建文件夹: {labels_dir}')
os.makedirs(labels_dir, exist_ok=True)

# 创建测试图片
img = Image.new('RGB', (200, 80), color='white')
for i in range(1, 4):
    img_path = os.path.join(screenshots_dir, f'test{i}.png')
    print(f'创建图片: {img_path}')
    img.save(img_path)

print('完成！')
print(f'screenshots 内容: {os.listdir(screenshots_dir)}')
