#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证码截图工具
功能：框选区域后，点击任意位置截取该区域并保存
快捷键：ESC 退出，R 重新框选
"""

import sys
import os
from pathlib import Path

LOG_FILE = None

def log(msg):
    """同时输出到控制台和日志文件"""
    print(msg)
    if LOG_FILE:
        LOG_FILE.write(msg + "\n")
        LOG_FILE.flush()

from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt, QRect, QPoint, QSize, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QPixmap, QGuiApplication, QScreen

try:
    from pynput import mouse
    HAS_PYNPUT = True
except ImportError:
    HAS_PYNPUT = False
    log("警告: pynput 未安装，将使用窗口模式")


class SelectionWindow(QWidget):
    """框选区域窗口"""
    
    def __init__(self, on_complete):
        super().__init__()
        self.on_complete = on_complete
        self.start_point = None
        self.end_point = None
        self.is_selecting = False
        self.selection_rect = None
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowState(Qt.WindowFullScreen)
        
        screen = QGuiApplication.primaryScreen()
        geometry = screen.geometry()
        self.setGeometry(geometry)
        
        self.setMouseTracking(True)
        self.setCursor(Qt.CrossCursor)
        
    def paintEvent(self, event):
        """绘制选择框和覆盖层"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))
        
        if self.start_point and self.end_point:
            selection_rect = QRect(self.start_point, self.end_point).normalized()
            
            painter.fillRect(selection_rect, QColor(0, 0, 0, 0))
            
            pen = QPen(QColor(0, 120, 215), 2)
            painter.setPen(pen)
            painter.drawRect(selection_rect)
            
            size_text = f"{selection_rect.width()} x {selection_rect.height()}"
            font = QFont("Microsoft YaHei", 10)
            painter.setFont(font)
            painter.setPen(QColor(255, 255, 255))
            
            text_pos = selection_rect.bottomRight() + QPoint(5, 15)
            if text_pos.x() + 100 > self.width():
                text_pos.setX(selection_rect.bottomLeft().x())
            if text_pos.y() > self.height() - 20:
                text_pos.setY(selection_rect.topRight().y() - 5)
                
            painter.drawText(text_pos, size_text)
            
    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton:
            self.start_point = event.pos()
            self.end_point = event.pos()
            self.is_selecting = True
            self.update()
            
    def mouseMoveEvent(self, event):
        """鼠标移动事件"""
        if self.is_selecting:
            self.end_point = event.pos()
            self.update()
            
    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        if event.button() == Qt.LeftButton and self.is_selecting:
            self.is_selecting = False
            self.end_point = event.pos()
            
            self.selection_rect = QRect(self.start_point, self.end_point).normalized()
            if self.selection_rect.width() > 10 and self.selection_rect.height() > 10:
                self.hide()
                self.on_complete(self.selection_rect)
            else:
                self.start_point = None
                self.end_point = None
                self.selection_rect = None
                self.update()
                
    def keyPressEvent(self, event):
        """键盘事件"""
        if event.key() == Qt.Key_Escape:
            QApplication.quit()


class StatusWindow(QWidget):
    """状态显示窗口"""
    
    def __init__(self):
        super().__init__()
        self.count = 0
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        self.setFixedSize(280, 140)
        
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(0, 120, 215, 240);
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        title_label = QLabel("验证码截图工具")
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
                font-family: "Microsoft YaHei";
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        self.count_label = QLabel("已截图: 0 张")
        self.count_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
                font-family: "Microsoft YaHei";
            }
        """)
        self.count_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.count_label)
        
        hint_label = QLabel("点击屏幕截图\nR重选区域 | ESC退出")
        hint_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 200);
                font-size: 12px;
                font-family: "Microsoft YaHei";
            }
        """)
        hint_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint_label)
        
        self.move_to_corner()
        
    def move_to_corner(self):
        """移动窗口到屏幕右上角"""
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        x = screen_geometry.width() - self.width() - 20
        y = 20
        self.move(x, y)
        
    def update_count(self, count):
        """更新计数显示"""
        self.count = count
        self.count_label.setText(f"已截图: {count} 张")
        
    def mousePressEvent(self, event):
        """允许拖动窗口"""
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
            
    def mouseMoveEvent(self, event):
        """拖动窗口"""
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()


class ScreenshotTool(QObject):
    """截图工具主类"""
    
    finished = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        
        self.selection_rect = None
        self.screenshot_count = 0
        self.screenshots_dir = Path(__file__).parent / "screenshots"
        
        self.selection_window = None
        self.status_window = None
        self.mouse_listener = None
        self.is_capturing = False
        
        self.ensure_screenshots_dir()
        self.load_existing_count()
        
    def ensure_screenshots_dir(self):
        """确保截图目录存在"""
        if not self.screenshots_dir.exists():
            self.screenshots_dir.mkdir(parents=True, exist_ok=True)
            log(f"创建截图目录: {self.screenshots_dir.absolute()}")
            
    def load_existing_count(self):
        """加载已有截图数量"""
        if self.screenshots_dir.exists():
            existing_files = list(self.screenshots_dir.glob("captcha_*.png"))
            if existing_files:
                max_num = 0
                for f in existing_files:
                    try:
                        num = int(f.stem.split('_')[1])
                        max_num = max(max_num, num)
                    except (IndexError, ValueError):
                        continue
                self.screenshot_count = max_num
                log(f"检测到已有 {self.screenshot_count} 张截图")
                
    def get_next_filename(self):
        """获取下一个文件名"""
        self.screenshot_count += 1
        filename = f"captcha_{self.screenshot_count:04d}.png"
        return self.screenshots_dir / filename
        
    def start_selection_mode(self):
        """开始框选模式"""
        log("=" * 50)
        log("验证码截图工具启动")
        log("=" * 50)
        log("使用说明:")
        log("1. 用鼠标拖动选择要截图的区域")
        log("2. 点击屏幕任意位置截取该区域")
        log("3. 按 R 重新选择区域")
        log("4. 按 ESC 退出程序")
        log("=" * 50)
        
        self.stop_mouse_listener()
        
        if self.status_window:
            self.status_window.hide()
            
        if not self.selection_window:
            self.selection_window = SelectionWindow(self.on_selection_complete)
        self.selection_window.show()
        self.selection_window.activateWindow()
        
    def on_selection_complete(self, rect):
        """框选完成回调"""
        self.selection_rect = rect
        log(f"选择区域: {rect.x()}, {rect.y()}, {rect.width()}x{rect.height()}")
        self.start_capture_mode()
        
    def start_capture_mode(self):
        """启动截图模式"""
        if not self.status_window:
            self.status_window = StatusWindow()
        self.status_window.update_count(self.screenshot_count)
        self.status_window.show()
        self.status_window.raise_()
        
        self.start_mouse_listener()
        
        log("进入截图模式，点击屏幕任意位置截图")
        
    def start_mouse_listener(self):
        """启动全局鼠标监听"""
        if HAS_PYNPUT:
            self.mouse_listener = mouse.Listener(on_click=self.on_global_click)
            self.mouse_listener.start()
            log("全局鼠标监听已启动")
        else:
            log("使用窗口模式监听点击")
            
    def stop_mouse_listener(self):
        """停止全局鼠标监听"""
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
            
    def on_global_click(self, x, y, button, pressed):
        """全局鼠标点击回调"""
        if pressed and button == mouse.Button.left:
            log(f"检测到左键点击: ({x}, {y})")
            QTimer.singleShot(0, self.capture_screenshot)
        elif pressed and button == mouse.Button.right:
            QTimer.singleShot(0, self.reset_selection)
            
    def capture_screenshot(self):
        """截取屏幕"""
        log("capture_screenshot 函数被调用")
        
        if not self.selection_rect:
            log("错误: 未选择截图区域")
            return
            
        try:
            screen = QGuiApplication.primaryScreen()
            screenshot = screen.grabWindow(0)
            cropped = screenshot.copy(self.selection_rect)
            
            filename = self.get_next_filename()
            cropped.save(str(filename), "PNG")
            
            log(f"截图已保存: {filename.absolute()}")
            
            if self.status_window:
                self.status_window.update_count(self.screenshot_count)
                
            self.show_capture_preview(cropped)
            
        except Exception as e:
            log(f"截图失败: {e}")
            import traceback
            log(traceback.format_exc())
            
    def show_capture_preview(self, pixmap):
        """显示截图预览"""
        preview = QWidget()
        preview.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        preview.setStyleSheet("background-color: white;")
        
        label = QLabel(preview)
        label.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        label.setAlignment(Qt.AlignCenter)
        
        preview.setFixedSize(label.pixmap().size() + QSize(20, 20))
        label.setGeometry(10, 10, label.pixmap().size().width(), label.pixmap().size().height())
        
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        x = (screen_geometry.width() - preview.width()) // 2
        y = (screen_geometry.height() - preview.height()) // 2
        preview.move(x, y)
        
        preview.show()
        QTimer.singleShot(200, preview.close)
        
    def reset_selection(self):
        """重新选择区域"""
        log("重新选择区域")
        self.start_selection_mode()
        
    def cleanup(self):
        """清理资源"""
        self.stop_mouse_listener()


def main():
    """主函数"""
    global LOG_FILE
    
    log_path = Path(__file__).parent / "screenshot_tool.log"
    LOG_FILE = open(log_path, "w", encoding="utf-8")
    
    if not HAS_PYNPUT:
        log("正在安装 pynput...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "pynput", "-q"])
        log("pynput 安装完成，请重新运行程序")
        LOG_FILE.close()
        return
    
    app = QApplication(sys.argv)
    
    try:
        tool = ScreenshotTool()
        tool.start_selection_mode()
        
        result = app.exec_()
        tool.cleanup()
        LOG_FILE.close()
        sys.exit(result)
    except Exception as e:
        log(f"程序错误: {e}")
        import traceback
        log(traceback.format_exc())
        LOG_FILE.close()
        sys.exit(1)


if __name__ == "__main__":
    main()
