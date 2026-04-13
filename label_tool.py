#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证码标注工具
功能：标注验证码图片，保存标注结果，支持导航和进度保存
"""

import os
import json
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from pathlib import Path


class CaptchaLabelTool:
    def __init__(self, root):
        self.root = root
        self.root.title("验证码标注工具")
        
        # 设置工作目录
        self.work_dir = Path(__file__).parent
        self.screenshots_dir = self.work_dir / "screenshots"
        self.labels_dir = self.work_dir / "labels"
        self.progress_file = self.work_dir / "progress.json"
        
        # 创建必要的文件夹
        self.screenshots_dir.mkdir(exist_ok=True)
        self.labels_dir.mkdir(exist_ok=True)
        
        # 初始化变量
        self.image_files = []
        self.current_index = 0
        self.current_image = None
        self.photo = None
        
        # 加载图片列表
        self.load_image_list()
        
        # 加载进度
        self.load_progress()
        
        # 创建界面
        self.create_widgets()
        
        # 显示第一张图片
        self.display_current_image()
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 绑定键盘快捷键
        self.root.bind('<Left>', lambda e: self.prev_image())
        self.root.bind('<Right>', lambda e: self.next_image())
        self.root.bind('<Escape>', lambda e: self.skip_image())
        
    def load_image_list(self):
        """加载所有图片文件"""
        # 支持的图片格式
        image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'}
        
        # 获取所有图片文件
        if self.screenshots_dir.exists():
            self.image_files = sorted([
                f for f in self.screenshots_dir.iterdir()
                if f.suffix.lower() in image_extensions
            ])
        
        if not self.image_files:
            messagebox.showwarning("提示", f"在 {self.screenshots_dir} 文件夹中没有找到图片文件！\n请将验证码图片放入该文件夹。")
    
    def load_progress(self):
        """加载进度"""
        if self.progress_file.exists():
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    progress = json.load(f)
                    self.current_index = progress.get('current_index', 0)
                    # 确保索引在有效范围内
                    if self.image_files:
                        self.current_index = min(self.current_index, len(self.image_files) - 1)
                    else:
                        self.current_index = 0
            except Exception as e:
                print(f"加载进度失败: {e}")
                self.current_index = 0
    
    def save_progress(self):
        """保存进度"""
        try:
            progress = {
                'current_index': self.current_index
            }
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存进度失败: {e}")
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 图片显示区域
        image_frame = tk.Frame(main_frame, relief=tk.SUNKEN, bd=2)
        image_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.image_label = tk.Label(image_frame, text="等待加载图片...", bg='white')
        self.image_label.pack(fill=tk.BOTH, expand=True)
        
        # 输入区域
        input_frame = tk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(input_frame, text="验证码内容:", font=('Arial', 12)).pack(side=tk.LEFT, padx=(0, 10))
        
        self.input_entry = tk.Entry(input_frame, font=('Arial', 14), width=30)
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.input_entry.bind('<Return>', self.on_enter_pressed)
        self.input_entry.focus_set()
        
        # 进度显示区域
        progress_frame = tk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress_label = tk.Label(progress_frame, text="进度: 0/0", font=('Arial', 11))
        self.progress_label.pack(side=tk.LEFT)
        
        self.status_label = tk.Label(progress_frame, text="", font=('Arial', 11), fg='blue')
        self.status_label.pack(side=tk.RIGHT)
        
        # 按钮区域
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # 第一行按钮
        button_row1 = tk.Frame(button_frame)
        button_row1.pack(fill=tk.X, pady=(0, 5))
        
        self.prev_btn = tk.Button(button_row1, text="上一张 (←)", command=self.prev_image, 
                                   font=('Arial', 10), width=12)
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.next_btn = tk.Button(button_row1, text="下一张 (→)", command=self.next_image, 
                                   font=('Arial', 10), width=12)
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        self.skip_btn = tk.Button(button_row1, text="跳过 (Esc)", command=self.skip_image, 
                                   font=('Arial', 10), width=12)
        self.skip_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_btn = tk.Button(button_row1, text="保存 (Enter)", command=self.save_label, 
                                   font=('Arial', 10), width=12, bg='#4CAF50', fg='white')
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        # 第二行按钮
        button_row2 = tk.Frame(button_frame)
        button_row2.pack(fill=tk.X)
        
        self.first_unlabeled_btn = tk.Button(button_row2, text="跳到未标注", 
                                              command=self.jump_to_first_unlabeled, 
                                              font=('Arial', 10), width=15)
        self.first_unlabeled_btn.pack(side=tk.LEFT, padx=5)
        
        self.delete_btn = tk.Button(button_row2, text="删除标注", command=self.delete_label, 
                                     font=('Arial', 10), width=12, bg='#f44336', fg='white')
        self.delete_btn.pack(side=tk.LEFT, padx=5)
        
        # 设置窗口大小和位置
        self.root.geometry("800x600")
        self.root.minsize(600, 500)
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_window_resize)
    
    def display_current_image(self):
        """显示当前图片"""
        if not self.image_files:
            self.image_label.config(text="没有图片可显示", image='')
            self.update_progress()
            return
        
        if 0 <= self.current_index < len(self.image_files):
            image_path = self.image_files[self.current_index]
            
            try:
                # 加载图片
                self.current_image = Image.open(image_path)
                
                # 调整图片大小以适应显示区域
                self.resize_and_display_image()
                
                # 更新窗口标题
                self.root.title(f"验证码标注工具 - {image_path.name}")
                
                # 加载已有的标注
                self.load_existing_label()
                
                # 更新进度
                self.update_progress()
                
            except Exception as e:
                messagebox.showerror("错误", f"无法加载图片 {image_path.name}:\n{e}")
                self.image_label.config(text=f"无法加载图片: {image_path.name}", image='')
        else:
            self.image_label.config(text="没有更多图片", image='')
    
    def resize_and_display_image(self):
        """调整图片大小并显示"""
        if not self.current_image:
            return
        
        # 获取显示区域的大小
        self.image_label.update_idletasks()
        label_width = self.image_label.winfo_width()
        label_height = self.image_label.winfo_height()
        
        # 如果还没有实际大小，使用默认值
        if label_width < 10:
            label_width = 780
        if label_height < 10:
            label_height = 400
        
        # 计算缩放比例
        img_width, img_height = self.current_image.size
        scale_w = label_width / img_width
        scale_h = label_height / img_height
        scale = min(scale_w, scale_h, 1.0)  # 不放大，只缩小
        
        # 缩放图片
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        # 使用高质量的重采样方法
        if new_width > 0 and new_height > 0:
            resized_image = self.current_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(resized_image)
            self.image_label.config(image=self.photo, text='')
    
    def on_window_resize(self, event):
        """窗口大小变化时重新调整图片"""
        if event.widget == self.root and self.current_image:
            # 使用 after 来避免频繁调用
            if hasattr(self, '_resize_after_id'):
                self.root.after_cancel(self._resize_after_id)
            self._resize_after_id = self.root.after(100, self.resize_and_display_image)
    
    def load_existing_label(self):
        """加载已有的标注"""
        if not self.image_files:
            return
        
        image_path = self.image_files[self.current_index]
        label_path = self.labels_dir / f"{image_path.stem}.txt"
        
        # 清空输入框
        self.input_entry.delete(0, tk.END)
        
        if label_path.exists():
            try:
                with open(label_path, 'r', encoding='utf-8') as f:
                    label = f.read().strip()
                    self.input_entry.insert(0, label)
                    self.status_label.config(text="已标注", fg='green')
            except Exception as e:
                print(f"加载标注失败: {e}")
                self.status_label.config(text="", fg='blue')
        else:
            self.status_label.config(text="未标注", fg='orange')
    
    def save_label(self):
        """保存标注"""
        if not self.image_files:
            return
        
        label = self.input_entry.get().strip()
        
        if not label:
            messagebox.showwarning("警告", "请输入验证码内容！")
            return
        
        image_path = self.image_files[self.current_index]
        label_path = self.labels_dir / f"{image_path.stem}.txt"
        
        try:
            with open(label_path, 'w', encoding='utf-8') as f:
                f.write(label)
            
            self.status_label.config(text="已保存", fg='green')
            
            # 自动跳转到下一张
            if self.current_index < len(self.image_files) - 1:
                self.current_index += 1
                self.display_current_image()
            else:
                messagebox.showinfo("完成", "所有图片已标注完成！")
        
        except Exception as e:
            messagebox.showerror("错误", f"保存标注失败:\n{e}")
    
    def on_enter_pressed(self, event):
        """按下 Enter 键时保存"""
        self.save_label()
    
    def prev_image(self):
        """显示上一张图片"""
        if not self.image_files:
            return
        
        if self.current_index > 0:
            self.current_index -= 1
            self.display_current_image()
        else:
            messagebox.showinfo("提示", "已经是第一张图片了")
    
    def next_image(self):
        """显示下一张图片"""
        if not self.image_files:
            return
        
        if self.current_index < len(self.image_files) - 1:
            self.current_index += 1
            self.display_current_image()
        else:
            messagebox.showinfo("提示", "已经是最后一张图片了")
    
    def skip_image(self):
        """跳过当前图片"""
        if not self.image_files:
            return
        
        if self.current_index < len(self.image_files) - 1:
            self.current_index += 1
            self.display_current_image()
        else:
            messagebox.showinfo("提示", "已经是最后一张图片了")
    
    def jump_to_first_unlabeled(self):
        """跳转到第一张未标注的图片"""
        if not self.image_files:
            return
        
        for i, image_path in enumerate(self.image_files):
            label_path = self.labels_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                self.current_index = i
                self.display_current_image()
                return
        
        messagebox.showinfo("完成", "所有图片都已标注！")
    
    def delete_label(self):
        """删除当前图片的标注"""
        if not self.image_files:
            return
        
        image_path = self.image_files[self.current_index]
        label_path = self.labels_dir / f"{image_path.stem}.txt"
        
        if label_path.exists():
            if messagebox.askyesno("确认", f"确定要删除 {image_path.name} 的标注吗？"):
                try:
                    label_path.unlink()
                    self.input_entry.delete(0, tk.END)
                    self.status_label.config(text="已删除", fg='red')
                    messagebox.showinfo("成功", "标注已删除")
                except Exception as e:
                    messagebox.showerror("错误", f"删除标注失败:\n{e}")
        else:
            messagebox.showinfo("提示", "该图片还没有标注")
    
    def update_progress(self):
        """更新进度显示"""
        if not self.image_files:
            self.progress_label.config(text="进度: 0/0")
            return
        
        # 统计已标注数量
        labeled_count = 0
        for image_path in self.image_files:
            label_path = self.labels_dir / f"{image_path.stem}.txt"
            if label_path.exists():
                labeled_count += 1
        
        total = len(self.image_files)
        current = self.current_index + 1
        
        self.progress_label.config(text=f"进度: {labeled_count}/{total} 已标注 | 当前: {current}/{total}")
    
    def on_closing(self):
        """窗口关闭时保存进度"""
        self.save_progress()
        self.root.destroy()


def main():
    """主函数"""
    root = tk.Tk()
    app = CaptchaLabelTool(root)
    root.mainloop()


if __name__ == "__main__":
    main()
