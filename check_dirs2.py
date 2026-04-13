import os

base_dir = r'c:\某个屎山王占的验证码专用ai'
screenshots_dir = os.path.join(base_dir, 'screenshots')
labels_dir = os.path.join(base_dir, 'labels')

with open(r'c:\某个屎山王占的验证码专用ai\check_result.txt', 'w', encoding='utf-8') as f:
    f.write(f'当前工作目录: {os.getcwd()}\n')
    f.write(f'基础目录: {base_dir}\n')
    f.write(f'基础目录存在: {os.path.exists(base_dir)}\n')
    f.write(f'基础目录内容: {os.listdir(base_dir)}\n')
    f.write(f'screenshots 目录: {screenshots_dir}\n')
    f.write(f'screenshots 存在: {os.path.exists(screenshots_dir)}\n')
    f.write(f'labels 目录: {labels_dir}\n')
    f.write(f'labels 存在: {os.path.exists(labels_dir)}\n')
    
    if os.path.exists(screenshots_dir):
        f.write(f'screenshots 内容: {os.listdir(screenshots_dir)}\n')
    if os.path.exists(labels_dir):
        f.write(f'labels 内容: {os.listdir(labels_dir)}\n')

print('检查完成，结果已保存到 check_result.txt')
