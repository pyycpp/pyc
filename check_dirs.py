import os

base_dir = r'c:\某个屎山王占的验证码专用ai'
screenshots_dir = os.path.join(base_dir, 'screenshots')
labels_dir = os.path.join(base_dir, 'labels')

print(f'当前工作目录: {os.getcwd()}')
print(f'基础目录: {base_dir}')
print(f'基础目录存在: {os.path.exists(base_dir)}')
print(f'基础目录内容: {os.listdir(base_dir)}')
print(f'screenshots 目录: {screenshots_dir}')
print(f'screenshots 存在: {os.path.exists(screenshots_dir)}')
print(f'labels 目录: {labels_dir}')
print(f'labels 存在: {os.path.exists(labels_dir)}')

if os.path.exists(screenshots_dir):
    print(f'screenshots 内容: {os.listdir(screenshots_dir)}')
if os.path.exists(labels_dir):
    print(f'labels 内容: {os.listdir(labels_dir)}')
