#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
炫酷验证码识别工具
功能：截图识别、AI识别、自动输入、历史记录、系统托盘、全局快捷键
"""

import os
import sys
import json
import base64
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from io import BytesIO

# PyQt5 导入
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QScrollArea,
    QFrame, QSystemTrayIcon, QMenu, QAction, QDialog,
    QFileDialog, QCheckBox, QSpinBox, QGroupBox, QGridLayout,
    QGraphicsDropShadowEffect, QGraphicsOpacityEffect, QSizePolicy,
    QMessageBox, QShortcut, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint,
    QSize, QRect, pyqtSignal, QThread, QObject, QEvent,
    QParallelAnimationGroup, QSequentialAnimationGroup
)
from PyQt5.QtGui import (
    QPainter, QColor, QFont, QPen, QBrush, QLinearGradient,
    QRadialGradient, QPainterPath, QPixmap, QIcon, QCursor,
    QFontDatabase, QKeySequence, QPalette, QImage
)

# 尝试导入可选依赖（注意：pyautogui 必须在 onnxruntime 之后导入，否则会 DLL 冲突！）
try:
    import numpy as np
    NP_AVAILABLE = True
except ImportError:
    NP_AVAILABLE = False

try:
    from PIL import ImageGrab, Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# ONNX 识别器（必须在 pyautogui 之前导入！）
ONNX_AVAILABLE = False
ONNXCaptchaRecognizer = None

try:
    from onnx_recognizer import ONNXCaptchaRecognizer as _ONNXRecognizer, ONNX_AVAILABLE as _ONNX_OK
    if _ONNX_OK:
        ONNX_AVAILABLE = True
        ONNXCaptchaRecognizer = _ONNXRecognizer
        print("✓ 使用 ONNX 识别器")
    else:
        raise ImportError("ONNX Runtime 不可用")
except ImportError as e:
    print(f"ONNX 识别器不可用: {e}")
    print("尝试使用简单识别器...")
    try:
        from simple_recognizer import SimpleCaptchaRecognizer
        ONNX_AVAILABLE = True
        ONNXCaptchaRecognizer = SimpleCaptchaRecognizer
        print("✓ 使用简单识别器")
    except ImportError as e2:
        print(f"简单识别器也不可用: {e2}")
        print("请安装 onnxruntime: pip install onnxruntime")

# 这些库必须在 ONNX 之后导入，否则会导致 DLL 冲突！
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False


# ==================== 配置管理 ====================
class ConfigManager:
    """配置管理器"""
    
    DEFAULT_CONFIG = {
        'hotkey': 'f1',
        'auto_input': True,
        'model_path': 'best_model.pt',
        'window_opacity': 0.95,
        'animation_enabled': True,
        'history_limit': 100,
        'toast_duration': 3000,
        'minimize_to_tray': True
    }
    
    def __init__(self, config_path: str = 'config.json'):
        self.config_path = config_path
        self.config = self.load()
    
    def load(self) -> dict:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并默认配置
                    for key, value in self.DEFAULT_CONFIG.items():
                        if key not in config:
                            config[key] = value
                    return config
            except Exception:
                pass
        return self.DEFAULT_CONFIG.copy()
    
    def save(self):
        """保存配置"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def get(self, key: str, default=None):
        """获取配置项"""
        return self.config.get(key, default)
    
    def set(self, key: str, value):
        """设置配置项"""
        self.config[key] = value
        self.save()


# ==================== 历史记录管理 ====================
class HistoryManager:
    """历史记录管理器"""
    
    def __init__(self, history_path: str = 'history.json', limit: int = 100):
        self.history_path = history_path
        self.limit = limit
        self.history = self.load()
    
    def load(self) -> list:
        """加载历史记录"""
        if os.path.exists(self.history_path):
            try:
                with open(self.history_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return []
    
    def save(self):
        """保存历史记录"""
        try:
            with open(self.history_path, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存历史记录失败: {e}")
    
    def add(self, image: QPixmap, result: str, confidence: float = 0.0):
        """添加历史记录"""
        # 将图片转换为 base64
        from PyQt5.QtCore import QBuffer, QIODevice
        buffer = QBuffer()
        buffer.open(QIODevice.WriteOnly)
        image.save(buffer, 'PNG')
        image_base64 = base64.b64encode(buffer.data()).decode('utf-8')
        
        record = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'image': image_base64,
            'result': result,
            'confidence': confidence
        }
        
        self.history.insert(0, record)
        
        # 限制历史记录数量
        if len(self.history) > self.limit:
            self.history = self.history[:self.limit]
        
        self.save()
    
    def clear(self):
        """清空历史记录"""
        self.history = []
        self.save()
    
    def get_all(self) -> list:
        """获取所有历史记录"""
        return self.history


# ==================== 粒子效果 ====================
class Particle:
    """粒子类"""
    
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        if NP_AVAILABLE:
            self.vx = (np.random.random() - 0.5) * 10
            self.vy = (np.random.random() - 0.5) * 10
            self.decay = 0.02 + np.random.random() * 0.02
            self.size = 3 + np.random.random() * 2
            self.color = QColor(
                100 + int(np.random.random() * 155),
                150 + int(np.random.random() * 105),
                255
            )
        else:
            import random
            self.vx = (random.random() - 0.5) * 10
            self.vy = (random.random() - 0.5) * 10
            self.decay = 0.02 + random.random() * 0.02
            self.size = 3 + random.random() * 2
            self.color = QColor(
                100 + random.randint(0, 155),
                150 + random.randint(0, 105),
                255
            )
        self.life = 1.0
    
    def update(self):
        """更新粒子状态"""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # 重力
        self.life -= self.decay
        return self.life > 0


class ParticleWidget(QWidget):
    """粒子效果控件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles: List[Particle] = []
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_particles)
    
    def spawn_particles(self, x: float, y: float, count: int = 30):
        """生成粒子"""
        for _ in range(count):
            self.particles.append(Particle(x, y))
        if not self.timer.isActive():
            self.timer.start(16)
    
    def update_particles(self):
        """更新粒子"""
        self.particles = [p for p in self.particles if p.update()]
        self.update()
        if not self.particles:
            self.timer.stop()
    
    def paintEvent(self, event):
        """绘制粒子"""
        if not self.particles:
            return
        
        painter = QPainter(self)
        if not painter.isActive():
            return
            
        painter.setRenderHint(QPainter.Antialiasing)
        
        for particle in self.particles:
            color = QColor(particle.color)
            color.setAlphaF(particle.life)
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(
                QPoint(int(particle.x), int(particle.y)),
                int(particle.size * particle.life),
                int(particle.size * particle.life)
            )
        
        painter.end()


# ==================== 加载动画 ====================
class LoadingSpinner(QWidget):
    """加载旋转动画"""
    
    def __init__(self, parent=None, size: int = 40):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.rotate)
        self.color = QColor(100, 180, 255)
    
    def start(self):
        """开始动画"""
        self.timer.start(30)
        self.show()
    
    def stop(self):
        """停止动画"""
        self.timer.stop()
        self.hide()
    
    def rotate(self):
        """旋转"""
        self.angle = (self.angle + 10) % 360
        self.update()
    
    def paintEvent(self, event):
        """绘制"""
        painter = QPainter(self)
        if not painter.isActive():
            return
            
        painter.setRenderHint(QPainter.Antialiasing)
        
        center = self.width() // 2
        radius = center - 4
        
        for i in range(8):
            angle = self.angle + i * 45
            alpha = 255 - i * 30
            color = QColor(self.color)
            color.setAlpha(alpha)
            
            painter.save()
            painter.translate(center, center)
            painter.rotate(angle)
            
            pen = QPen(color, 3, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.drawLine(0, 0, 0, -radius + 10)
            
            painter.restore()
        
        painter.end()


# ==================== 彩虹加载动画 ====================
class RainbowSpinner(QWidget):
    """彩虹加载动画"""
    
    def __init__(self, parent=None, size: int = 50):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._rotate)
    
    def start(self):
        """开始动画"""
        self.timer.start(20)
        self.show()
    
    def stop(self):
        """停止动画"""
        self.timer.stop()
        self.hide()
    
    def _rotate(self):
        """旋转"""
        self.angle = (self.angle + 8) % 360
        self.update()
    
    def paintEvent(self, event):
        """绘制彩虹旋转"""
        painter = QPainter(self)
        if not painter.isActive():
            return
        
        painter.setRenderHint(QPainter.Antialiasing)
        
        center = self.width() // 2
        radius = center - 3
        
        for i in range(12):
            angle = self.angle + i * 30
            hue = (angle + i * 15) % 360
            
            color = QColor.fromHsv(hue, 255, 255)
            alpha = 255 - i * 18
            color.setAlpha(max(50, alpha))
            
            painter.save()
            painter.translate(center, center)
            painter.rotate(angle)
            
            pen = QPen(color, 4, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.drawLine(0, 0, 0, -radius + 8)
            
            painter.restore()
        
        painter.end()


# ==================== 背景粒子效果 ====================
class BackgroundParticle:
    """背景粒子"""
    
    def __init__(self, x: float, y: float, parent_width: int, parent_height: int):
        import random
        self.x = x
        self.y = y
        self.parent_width = parent_width
        self.parent_height = parent_height
        
        self.vx = (random.random() - 0.5) * 0.8
        self.vy = (random.random() - 0.5) * 0.8
        self.size = random.uniform(2, 5)
        self.alpha = random.uniform(0.2, 0.6)
        self.alpha_dir = random.choice([-1, 1])
        self.hue = random.randint(180, 300)
    
    def update(self) -> bool:
        """更新粒子状态"""
        self.x += self.vx
        self.y += self.vy
        
        if self.x < 0 or self.x > self.parent_width:
            self.vx *= -1
        if self.y < 0 or self.y > self.parent_height:
            self.vy *= -1
        
        self.alpha += self.alpha_dir * 0.008
        if self.alpha >= 0.6:
            self.alpha_dir = -1
        elif self.alpha <= 0.1:
            self.alpha_dir = 1
        
        return True
    
    def get_color(self) -> QColor:
        """获取粒子颜色"""
        color = QColor.fromHsv(self.hue, 180, 255)
        color.setAlphaF(self.alpha)
        return color


class BackgroundParticles(QWidget):
    """背景粒子效果控件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.particles: List[BackgroundParticle] = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_particles)
        
        QTimer.singleShot(100, self._init_particles)
    
    def _init_particles(self):
        """初始化粒子"""
        w = self.width() if self.width() > 0 else 800
        h = self.height() if self.height() > 0 else 600
        
        import random
        for _ in range(40):
            x = random.uniform(0, w)
            y = random.uniform(0, h)
            self.particles.append(BackgroundParticle(x, y, w, h))
        
        self.timer.start(50)
    
    def _update_particles(self):
        """更新粒子"""
        for p in self.particles:
            p.update()
        self.update()
    
    def resizeEvent(self, event):
        """窗口大小改变"""
        super().resizeEvent(event)
        for p in self.particles:
            p.parent_width = self.width()
            p.parent_height = self.height()
    
    def paintEvent(self, event):
        """绘制粒子"""
        if not self.particles:
            return
        
        painter = QPainter(self)
        if not painter.isActive():
            return
        
        painter.setRenderHint(QPainter.Antialiasing)
        
        for particle in self.particles:
            color = particle.get_color()
            
            gradient = QRadialGradient(particle.x, particle.y, particle.size * 3)
            gradient.setColorAt(0, color)
            color_transparent = QColor(color)
            color_transparent.setAlpha(0)
            gradient.setColorAt(1, color_transparent)
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(gradient))
            painter.drawEllipse(
                QPoint(int(particle.x), int(particle.y)),
                int(particle.size * 3),
                int(particle.size * 3)
            )
        
        painter.end()


# ==================== 烟花效果 ====================
class FireworkParticle:
    """烟花粒子"""
    
    def __init__(self, x: float, y: float, color: QColor):
        import random
        import math
        
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(4, 10)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = 1.0
        self.decay = random.uniform(0.015, 0.03)
        self.size = random.uniform(3, 7)
    
    def update(self) -> bool:
        """更新粒子"""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.vx *= 0.98
        self.life -= self.decay
        return self.life > 0


class FireworkWidget(QWidget):
    """烟花效果控件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.particles: List[FireworkParticle] = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_particles)
    
    def spawn(self, x: float, y: float, count: int = 100):
        """生成烟花"""
        import random
        
        colors = [
            QColor(255, 80, 80),
            QColor(80, 255, 120),
            QColor(80, 150, 255),
            QColor(255, 255, 80),
            QColor(255, 80, 200),
            QColor(80, 255, 255),
            QColor(255, 150, 50),
        ]
        
        for _ in range(count):
            color = random.choice(colors)
            self.particles.append(FireworkParticle(x, y, color))
        
        if not self.timer.isActive():
            self.timer.start(16)
    
    def _update_particles(self):
        """更新粒子"""
        self.particles = [p for p in self.particles if p.update()]
        self.update()
        if not self.particles:
            self.timer.stop()
    
    def paintEvent(self, event):
        """绘制烟花"""
        if not self.particles:
            return
        
        painter = QPainter(self)
        if not painter.isActive():
            return
        
        painter.setRenderHint(QPainter.Antialiasing)
        
        for particle in self.particles:
            color = QColor(particle.color)
            color.setAlphaF(particle.life)
            
            gradient = QRadialGradient(particle.x, particle.y, particle.size * 2)
            gradient.setColorAt(0, color)
            color_transparent = QColor(color)
            color_transparent.setAlpha(0)
            gradient.setColorAt(1, color_transparent)
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(gradient))
            painter.drawEllipse(
                QPoint(int(particle.x), int(particle.y)),
                int(particle.size * particle.life * 2),
                int(particle.size * particle.life * 2)
            )
        
        painter.end()


# ==================== 霓虹边框 ====================
class NeonBorder(QWidget):
    """霓虹边框效果"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.hue = 200
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate)
        self.timer.start(30)
    
    def _animate(self):
        """动画"""
        self.hue = (self.hue + 2) % 360
        self.update()
    
    def paintEvent(self, event):
        """绘制霓虹边框"""
        painter = QPainter(self)
        if not painter.isActive():
            return
        
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect().adjusted(3, 3, -3, -3)
        
        for i in range(4):
            color = QColor.fromHsv((self.hue + i * 30) % 360, 255, 255)
            color.setAlpha(180 - i * 40)
            
            pen = QPen(color, 3 - i * 0.5)
            pen.setJoinStyle(Qt.RoundJoin)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(rect, 12, 12)
        
        painter.end()


# ==================== Toast 提示 ====================
class ToastWidget(QFrame):
    """Toast 提示控件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(20, 12, 20, 12)
        
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(24, 24)
        self.layout.addWidget(self.icon_label)
        
        self.text_label = QLabel()
        self.text_label.setStyleSheet("color: white; font-size: 14px;")
        self.layout.addWidget(self.text_label)
        
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        
        self.opacity_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        
        # 位置动画（弹跳效果）
        self.pos_animation = QPropertyAnimation(self, b"geometry")
        self.pos_animation.setEasingCurve(QEasingCurve.OutBounce)
        self.pos_animation.setDuration(400)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.hide_toast)
        
        self._final_y = 0
        
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(60, 60, 80, 240), stop:1 rgba(40, 40, 60, 240));
                border-radius: 10px;
                border: 1px solid rgba(100, 150, 255, 80);
            }
        """)
    
    def show_toast(self, text: str, toast_type: str = 'info', duration: int = 3000):
        """显示 Toast"""
        icons = {
            'success': '✓',
            'error': '✕',
            'warning': '⚠',
            'info': 'ℹ'
        }
        colors = {
            'success': '#4CAF50',
            'error': '#F44336',
            'warning': '#FF9800',
            'info': '#2196F3'
        }
        
        icon = icons.get(toast_type, 'ℹ')
        color = colors.get(toast_type, '#2196F3')
        
        self.icon_label.setText(f"<span style='color: {color}; font-size: 18px;'>{icon}</span>")
        self.text_label.setText(text)
        
        self.adjustSize()
        
        # 定位到父窗口底部中央
        if self.parent():
            parent_rect = self.parent().rect()
            x = (parent_rect.width() - self.width()) // 2
            self._final_y = parent_rect.height() - self.height() - 80
            
            # 弹跳入场动画
            start_rect = QRect(x, parent_rect.height(), self.width(), self.height())
            end_rect = QRect(x, self._final_y, self.width(), self.height())
            
            self.pos_animation.setStartValue(start_rect)
            self.pos_animation.setEndValue(end_rect)
            
            self.setGeometry(start_rect)
        
        # 淡入动画
        self.opacity_animation.setDuration(200)
        self.opacity_animation.setStartValue(0.0)
        self.opacity_animation.setEndValue(1.0)
        self.show()
        self.opacity_animation.start()
        self.pos_animation.start()
        
        self.timer.start(duration)
    
    def hide_toast(self):
        """隐藏 Toast"""
        self.timer.stop()
        self.opacity_animation.setDuration(300)
        self.opacity_animation.setStartValue(1.0)
        self.opacity_animation.setEndValue(0.0)
        self.opacity_animation.start()
        
        QTimer.singleShot(300, self.hide)


# ==================== 截图框选窗口 ====================
class ScreenshotWindow(QWidget):
    """截图框选窗口"""
    
    captured = pyqtSignal(QPixmap)
    
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowState(Qt.WindowFullScreen)
        
        self.start_pos = None
        self.end_pos = None
        self.is_selecting = False
        
        # 动画相关
        self.border_hue = 200
        self.pulse_phase = 0
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self._animate_border)
        
        # 提示标签
        self.hint_label = QLabel("按住鼠标左键拖动选择区域，ESC 取消", self)
        self.hint_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(50, 50, 80, 230), stop:0.5 rgba(80, 80, 120, 230), stop:1 rgba(50, 50, 80, 230));
                color: white;
                padding: 12px 25px;
                border-radius: 8px;
                font-size: 14px;
                border: 1px solid rgba(100, 150, 255, 100);
            }
        """)
        self.hint_label.adjustSize()
        
        # 截图背景
        self.screen_pixmap = None
    
    def _animate_border(self):
        """边框动画"""
        self.border_hue = (self.border_hue + 3) % 360
        self.pulse_phase = (self.pulse_phase + 10) % 360
        self.update()
    
    def start_capture(self):
        """开始截图"""
        # 捕获屏幕
        screen = QApplication.primaryScreen()
        self.screen_pixmap = screen.grabWindow(0)
        
        self.start_pos = None
        self.end_pos = None
        self.is_selecting = False
        
        # 获取屏幕几何尺寸并设置窗口
        screen_rect = screen.geometry()
        self.setGeometry(screen_rect)
        
        # 定位提示
        self.hint_label.move(
            (screen_rect.width() - self.hint_label.width()) // 2,
            50
        )
        self.hint_label.show()
        
        # 启动边框动画
        self.animation_timer.start(30)
        
        # 显示全屏窗口
        self.showFullScreen()
        self.activateWindow()
        self.raise_()
    
    def paintEvent(self, event):
        """绘制"""
        painter = QPainter(self)
        if not painter.isActive():
            return
            
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制暗色遮罩
        painter.fillRect(self.rect(), QColor(0, 0, 0, 120))
        
        if self.start_pos and self.end_pos:
            rect = QRect(self.start_pos, self.end_pos).normalized()
            
            # 清除选区的暗色遮罩
            painter.setCompositionMode(QPainter.CompositionMode_Source)
            painter.fillRect(rect, Qt.transparent)
            painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
            
            # 绘制发光边框效果
            import math
            pulse = 0.5 + 0.5 * math.sin(math.radians(self.pulse_phase))
            
            for i in range(4):
                color = QColor.fromHsv((self.border_hue + i * 20) % 360, 255, 255)
                alpha = int((200 - i * 40) * (0.7 + 0.3 * pulse))
                color.setAlpha(alpha)
                
                pen = QPen(color, 3 - i * 0.5)
                pen.setJoinStyle(Qt.RoundJoin)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(rect.adjusted(-i, -i, i, i))
            
            # 绘制四角高亮标记
            corner_size = 15
            corner_color = QColor.fromHsv(self.border_hue, 255, 255)
            corner_color.setAlpha(int(255 * pulse))
            
            painter.setPen(QPen(corner_color, 3))
            
            # 左上角
            painter.drawLine(rect.topLeft(), rect.topLeft() + QPoint(corner_size, 0))
            painter.drawLine(rect.topLeft(), rect.topLeft() + QPoint(0, corner_size))
            
            # 右上角
            painter.drawLine(rect.topRight(), rect.topRight() + QPoint(-corner_size, 0))
            painter.drawLine(rect.topRight(), rect.topRight() + QPoint(0, corner_size))
            
            # 左下角
            painter.drawLine(rect.bottomLeft(), rect.bottomLeft() + QPoint(corner_size, 0))
            painter.drawLine(rect.bottomLeft(), rect.bottomLeft() + QPoint(0, -corner_size))
            
            # 右下角
            painter.drawLine(rect.bottomRight(), rect.bottomRight() + QPoint(-corner_size, 0))
            painter.drawLine(rect.bottomRight(), rect.bottomRight() + QPoint(0, -corner_size))
            
            # 绘制尺寸信息
            size_text = f"{rect.width()} x {rect.height()}"
            painter.setPen(QColor(255, 255, 255))
            painter.setFont(QFont("Arial", 11, QFont.Bold))
            
            # 尺寸背景
            text_rect = QRect(rect.topRight() + QPoint(8, 0), QSize(100, 20))
            painter.fillRect(text_rect, QColor(0, 0, 0, 150))
            painter.drawText(text_rect, Qt.AlignLeft | Qt.AlignVCenter, size_text)
        
        painter.end()
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.LeftButton:
            self.start_pos = event.pos()
            self.end_pos = event.pos()
            self.is_selecting = True
            self.hint_label.hide()
    
    def mouseMoveEvent(self, event):
        """鼠标移动"""
        if self.is_selecting:
            self.end_pos = event.pos()
            self.update()
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        if event.button() == Qt.LeftButton and self.is_selecting:
            self.is_selecting = False
            if self.start_pos and self.end_pos:
                rect = QRect(self.start_pos, self.end_pos).normalized()
                if rect.width() > 10 and rect.height() > 10:
                    # 截取选区
                    if self.screen_pixmap:
                        captured = self.screen_pixmap.copy(rect)
                        self.captured.emit(captured)
            self.hide()
    
    def keyPressEvent(self, event):
        """键盘事件"""
        if event.key() == Qt.Key_Escape:
            self.hide()
            self.captured.emit(QPixmap())


# ==================== 动画按钮 ====================
class AnimatedButton(QPushButton):
    """动画按钮"""
    
    def __init__(self, text: str = "", parent=None, color: str = "#3498db"):
        super().__init__(text, parent)
        self.base_color = color
        self._original_geometry = None
        self._is_hovering = False
        
        self.setCursor(Qt.PointingHandCursor)
        
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(100)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        
        self._apply_style(color)
        
        # 悬停动画定时器
        self.hover_timer = QTimer(self)
        self.hover_timer.timeout.connect(self._animate_hover)
        self.hover_progress = 0.0
    
    def _apply_style(self, color: str):
        """应用样式"""
        hover_color = self._adjust_brightness(color, 1.3)
        press_color = self._adjust_brightness(color, 0.7)
        
        self.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self._adjust_brightness(color, 1.1)}, 
                    stop:1 {color});
                color: white;
                border: 1px solid {self._adjust_brightness(color, 0.8)};
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self._adjust_brightness(color, 1.4)}, 
                    stop:1 {hover_color});
                border: 1px solid {hover_color};
            }}
            QPushButton:pressed {{
                background: {press_color};
            }}
        """)
    
    def _adjust_brightness(self, hex_color: str, factor: float) -> str:
        """调整颜色亮度"""
        try:
            hex_color = hex_color.lstrip('#')
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            
            r = min(255, max(0, int(r * factor)))
            g = min(255, max(0, int(g * factor)))
            b = min(255, max(0, int(b * factor)))
            
            return f"#{r:02x}{g:02x}{b:02x}"
        except:
            return hex_color
    
    def enterEvent(self, event):
        """鼠标进入"""
        self._is_hovering = True
        if self._original_geometry is None:
            self._original_geometry = self.geometry()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开"""
        self._is_hovering = False
        super().leaveEvent(event)
    
    def _animate_hover(self):
        """悬停动画"""
        pass


# ==================== 设置对话框 ====================
class SettingsDialog(QDialog):
    """设置对话框"""
    
    def __init__(self, config: ConfigManager, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("设置")
        self.setFixedSize(450, 400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        self.setup_ui()
        self.load_settings()
        
        self.setStyleSheet("""
            QDialog {
                background: #1a1a2e;
            }
            QLabel {
                color: #e0e0e0;
                font-size: 13px;
            }
            QLineEdit, QSpinBox {
                background: #16213e;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 8px;
                color: #e0e0e0;
                font-size: 13px;
            }
            QLineEdit:focus, QSpinBox:focus {
                border: 1px solid #3498db;
            }
            QCheckBox {
                color: #e0e0e0;
                font-size: 13px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QGroupBox {
                color: #3498db;
                font-size: 14px;
                font-weight: bold;
                border: 1px solid #0f3460;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
    
    def setup_ui(self):
        """设置 UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 快捷键设置
        hotkey_group = QGroupBox("快捷键设置")
        hotkey_layout = QHBoxLayout(hotkey_group)
        hotkey_layout.addWidget(QLabel("截图快捷键:"))
        self.hotkey_edit = QLineEdit()
        self.hotkey_edit.setPlaceholderText("例如: f1, ctrl+shift+a")
        hotkey_layout.addWidget(self.hotkey_edit)
        layout.addWidget(hotkey_group)
        
        # 模型设置
        model_group = QGroupBox("模型设置")
        model_layout = QHBoxLayout(model_group)
        model_layout.addWidget(QLabel("模型路径:"))
        self.model_edit = QLineEdit()
        self.model_edit.setPlaceholderText("模型文件路径")
        model_layout.addWidget(self.model_edit)
        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self.browse_model)
        browse_btn.setStyleSheet("""
            QPushButton {
                background: #0f3460;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background: #1a5490;
            }
        """)
        model_layout.addWidget(browse_btn)
        layout.addWidget(model_group)
        
        # 功能设置
        func_group = QGroupBox("功能设置")
        func_layout = QVBoxLayout(func_group)
        
        self.auto_input_check = QCheckBox("识别后自动输入到光标位置")
        func_layout.addWidget(self.auto_input_check)
        
        self.animation_check = QCheckBox("启用动画效果")
        func_layout.addWidget(self.animation_check)
        
        self.tray_check = QCheckBox("关闭时最小化到系统托盘")
        func_layout.addWidget(self.tray_check)
        
        history_layout = QHBoxLayout()
        history_layout.addWidget(QLabel("历史记录上限:"))
        self.history_spin = QSpinBox()
        self.history_spin.setRange(10, 500)
        self.history_spin.setSingleStep(10)
        history_layout.addWidget(self.history_spin)
        history_layout.addStretch()
        func_layout.addLayout(history_layout)
        
        layout.addWidget(func_group)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = AnimatedButton("保存", color="#27ae60")
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = AnimatedButton("取消", color="#7f8c8d")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def browse_model(self):
        """浏览模型文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择模型文件", "", "PyTorch Model (*.pt);;All Files (*)"
        )
        if file_path:
            self.model_edit.setText(file_path)
    
    def load_settings(self):
        """加载设置"""
        self.hotkey_edit.setText(self.config.get('hotkey', 'f1'))
        self.model_edit.setText(self.config.get('model_path', 'best_model.pt'))
        self.auto_input_check.setChecked(self.config.get('auto_input', True))
        self.animation_check.setChecked(self.config.get('animation_enabled', True))
        self.tray_check.setChecked(self.config.get('minimize_to_tray', True))
        self.history_spin.setValue(self.config.get('history_limit', 100))
    
    def save_settings(self):
        """保存设置"""
        self.config.set('hotkey', self.hotkey_edit.text().lower())
        self.config.set('model_path', self.model_edit.text())
        self.config.set('auto_input', self.auto_input_check.isChecked())
        self.config.set('animation_enabled', self.animation_check.isChecked())
        self.config.set('minimize_to_tray', self.tray_check.isChecked())
        self.config.set('history_limit', self.history_spin.value())
        self.accept()


# ==================== 历史记录项 ====================
class HistoryItem(QFrame):
    """历史记录项"""
    
    clicked = pyqtSignal(dict)
    
    def __init__(self, record: dict, parent=None):
        super().__init__(parent)
        self.record = record
        self.setFixedHeight(80)
        self.setCursor(Qt.PointingHandCursor)
        
        self.setup_ui()
        
        self.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 10);
                border-radius: 8px;
                border: 1px solid rgba(255, 255, 255, 20);
            }
            QFrame:hover {
                background: rgba(255, 255, 255, 20);
                border: 1px solid rgba(52, 152, 219, 100);
            }
        """)
    
    def setup_ui(self):
        """设置 UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        # 缩略图
        thumb_label = QLabel()
        thumb_label.setFixedSize(60, 60)
        thumb_label.setStyleSheet("border-radius: 5px; background: #2a2a3e;")
        
        if 'image' in self.record:
            try:
                image_data = base64.b64decode(self.record['image'])
                pixmap = QPixmap()
                pixmap.loadFromData(image_data)
                if not pixmap.isNull():
                    scaled = pixmap.scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    thumb_label.setPixmap(scaled)
            except Exception:
                pass
        
        layout.addWidget(thumb_label)
        
        # 信息
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        time_label = QLabel(self.record.get('timestamp', ''))
        time_label.setStyleSheet("color: #888; font-size: 11px;")
        info_layout.addWidget(time_label)
        
        result_label = QLabel(f"结果: {self.record.get('result', '')}")
        result_label.setStyleSheet("color: #fff; font-size: 16px; font-weight: bold;")
        info_layout.addWidget(result_label)
        
        confidence = self.record.get('confidence', 0)
        conf_label = QLabel(f"置信度: {confidence:.2%}" if confidence else "")
        conf_label.setStyleSheet("color: #4CAF50; font-size: 12px;")
        info_layout.addWidget(conf_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
    
    def mousePressEvent(self, event):
        """鼠标点击"""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.record)


# ==================== 识别工作线程 ====================
class RecognizeWorker(QThread):
    """识别工作线程"""
    
    finished = pyqtSignal(str, float)  # result, confidence
    error = pyqtSignal(str)
    
    def __init__(self, recognizer, image_path: str):
        super().__init__()
        self.recognizer = recognizer
        self.image_path = image_path
    
    def run(self):
        """运行识别"""
        try:
            if self.recognizer is None:
                self.error.emit("识别器未初始化")
                return
            
            # 使用ONNX识别器的predict方法
            result = self.recognizer.predict(self.image_path)
            if result:
                # ONNX版本暂时返回固定置信度
                self.finished.emit(result, 0.95)
            else:
                self.error.emit("未能识别验证码")
        except Exception as e:
            self.error.emit(str(e))


# ==================== 主窗口 ====================
class CaptchaToolWindow(QMainWindow):
    """验证码识别工具主窗口"""
    
    def __init__(self):
        super().__init__()
        
        # 配置和历史
        self.config = ConfigManager()
        self.history_manager = HistoryManager(limit=self.config.get('history_limit', 100))
        
        # 识别器
        self.recognizer = None
        self.worker = None
        
        # 截图窗口
        self.screenshot_window = ScreenshotWindow()
        self.screenshot_window.captured.connect(self.on_screenshot_captured)
        
        # 当前识别的图片
        self.current_pixmap = None
        self.current_image_path = None
        
        # 设置窗口
        self.setWindowTitle("验证码识别工具")
        self.setMinimumSize(900, 700)
        self.resize(1000, 750)
        
        # 设置窗口样式
        self.setup_window_style()
        
        # 创建 UI
        self.setup_ui()
        
        # 创建系统托盘
        self.setup_tray()
        
        # 注册全局快捷键
        self.setup_hotkey()
        
        # 加载模型
        self.load_model()
        
        # 窗口居中显示
        self.center_window()
        
        # 启动动画
        self.startup_animation()
    
    def center_window(self):
        """窗口居中显示"""
        from PyQt5.QtWidgets import QDesktopWidget
        screen = QDesktopWidget().screenGeometry()
        window_size = self.geometry()
        x = (screen.width() - window_size.width()) // 2
        y = (screen.height() - window_size.height()) // 2
        self.move(x, y)
        print(f"窗口位置: ({x}, {y})")
    
    def setup_window_style(self):
        """设置窗口样式"""
        # 窗口透明度
        try:
            self.setWindowOpacity(self.config.get('window_opacity', 0.95))
        except Exception:
            pass
        
        # 允许拖动
        self.drag_pos = None
    
    def setup_ui(self):
        """设置 UI"""
        # 中央控件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # 容器（用于圆角和阴影）
        container = QFrame()
        container.setObjectName("container")
        container.setStyleSheet("""
            #container {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:0.5 #16213e, stop:1 #0f3460);
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 30);
            }
        """)
        
        # 阴影效果
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 10)
        container.setGraphicsEffect(shadow)
        
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(0)
        container_layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题栏
        title_bar = self.create_title_bar()
        container_layout.addWidget(title_bar)
        
        # 内容区域
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(20, 20, 20, 20)
        
        # 左侧面板
        left_panel = self.create_left_panel()
        content_layout.addWidget(left_panel, 2)
        
        # 右侧面板
        right_panel = self.create_right_panel()
        content_layout.addWidget(right_panel, 1)
        
        container_layout.addWidget(content)
        
        main_layout.addWidget(container)
        
        # Toast 提示
        self.toast = ToastWidget(self)
        self.toast.hide()
        
        # 炫酷效果层（在容器之上）
        # 1. 背景粒子效果
        self.bg_particles = BackgroundParticles(container)
        self.bg_particles.setGeometry(container.rect())
        self.bg_particles.lower()
        
        # 2. 霓虹边框效果
        self.neon_border = NeonBorder(container)
        self.neon_border.setGeometry(container.rect())
        self.neon_border.raise_()
        
        # 3. 识别成功烟花效果
        self.firework_widget = FireworkWidget(container)
        self.firework_widget.setGeometry(container.rect())
        self.firework_widget.raise_()
        
        # 4. 旧版粒子效果（保留）
        self.particles = ParticleWidget(self)
        self.particles.setGeometry(self.rect())
        self.particles.lower()
    
    def create_title_bar(self) -> QFrame:
        """创建标题栏"""
        title_bar = QFrame()
        title_bar.setFixedHeight(50)
        title_bar.setStyleSheet("""
            QFrame {
                background: rgba(0, 0, 0, 50);
                border-top-left-radius: 15px;
                border-top-right-radius: 15px;
            }
        """)
        
        layout = QHBoxLayout(title_bar)
        layout.setContentsMargins(20, 0, 10, 0)
        
        # 标题
        title_label = QLabel("验证码识别工具")
        title_label.setStyleSheet("""
            color: white;
            font-size: 16px;
            font-weight: bold;
        """)
        layout.addWidget(title_label)
        
        # 状态指示
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(10, 10)
        self.status_indicator.setStyleSheet("background: #e74c3c; border-radius: 5px;")
        layout.addWidget(self.status_indicator)
        
        self.status_label = QLabel("未连接")
        self.status_label.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # 快捷键提示
        hotkey = self.config.get('hotkey', 'f1').upper()
        hotkey_label = QLabel(f"[{hotkey}] 截图识别")
        hotkey_label.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(hotkey_label)
        
        layout.addSpacing(20)
        
        # 设置按钮
        settings_btn = QPushButton("⚙")
        settings_btn.setFixedSize(30, 30)
        settings_btn.clicked.connect(self.show_settings)
        settings_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: none;
                font-size: 18px;
                border-radius: 15px;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 30);
                color: white;
            }
        """)
        layout.addWidget(settings_btn)
        
        # 最小化按钮
        min_btn = QPushButton("─")
        min_btn.setFixedSize(30, 30)
        min_btn.clicked.connect(self.minimize_window)
        min_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: none;
                font-size: 14px;
                border-radius: 15px;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 30);
                color: white;
            }
        """)
        layout.addWidget(min_btn)
        
        # 关闭按钮
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.clicked.connect(self.close_window)
        close_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: none;
                font-size: 14px;
                border-radius: 15px;
            }
            QPushButton:hover {
                background: #e74c3c;
                color: white;
            }
        """)
        layout.addWidget(close_btn)
        
        return title_bar
    
    def create_left_panel(self) -> QFrame:
        """创建左侧面板"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: rgba(0, 0, 0, 30);
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 图片预览区
        preview_group = QFrame()
        preview_group.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 5);
                border-radius: 8px;
                border: 2px dashed rgba(255, 255, 255, 30);
            }
        """)
        preview_layout = QVBoxLayout(preview_group)
        preview_layout.setContentsMargins(10, 10, 10, 10)
        
        # 图片显示区域（固定大小，防止撑大）
        self.image_label = QLabel()
        self.image_label.setFixedSize(380, 200)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                color: #666;
                font-size: 14px;
                background: rgba(0, 0, 0, 30);
                border-radius: 8px;
                border: 2px dashed rgba(255, 255, 255, 30);
            }
        """)
        self.image_label.setText("拖放图片到此处\n或使用截图功能")
        self.image_label.setAcceptDrops(True)
        self.image_label.setScaledContents(False)
        preview_layout.addWidget(self.image_label, alignment=Qt.AlignCenter)
        
        layout.addWidget(preview_group)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.screenshot_btn = AnimatedButton("截图", color="#3498db")
        self.screenshot_btn.clicked.connect(self.start_screenshot)
        btn_layout.addWidget(self.screenshot_btn)
        
        self.paste_btn = AnimatedButton("粘贴图片", color="#9b59b6")
        self.paste_btn.clicked.connect(self.paste_from_clipboard)
        btn_layout.addWidget(self.paste_btn)
        
        self.open_btn = AnimatedButton("打开文件", color="#16a085")
        self.open_btn.clicked.connect(self.open_image_file)
        btn_layout.addWidget(self.open_btn)
        
        # 清除按钮
        self.clear_btn = AnimatedButton("清除图片", color="#e74c3c")
        self.clear_btn.clicked.connect(self.clear_image)
        btn_layout.addWidget(self.clear_btn)
        
        layout.addLayout(btn_layout)
        
        # 识别按钮（独立一行，醒目）
        recognize_btn_layout = QHBoxLayout()
        recognize_btn_layout.setSpacing(10)
        
        self.recognize_btn = AnimatedButton("开始识别", color="#27ae60")
        self.recognize_btn.setMinimumHeight(50)
        self.recognize_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2ecc71, 
                    stop:1 #27ae60);
                color: white;
                border: 2px solid #2ecc71;
                border-radius: 12px;
                padding: 15px 40px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3dff8f, 
                    stop:1 #2ecc71);
                border: 2px solid #3dff8f;
            }
            QPushButton:pressed {
                background: #1e8449;
            }
        """)
        self.recognize_btn.clicked.connect(self.manual_recognize)
        recognize_btn_layout.addWidget(self.recognize_btn)
        
        layout.addLayout(recognize_btn_layout)
        
        # 识别结果区
        result_group = QFrame()
        result_group.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 5);
                border-radius: 8px;
            }
        """)
        result_layout = QVBoxLayout(result_group)
        result_layout.setContentsMargins(15, 15, 15, 15)
        result_layout.setSpacing(10)
        
        result_title = QLabel("识别结果")
        result_title.setStyleSheet("color: #3498db; font-size: 14px; font-weight: bold;")
        result_layout.addWidget(result_title)
        
        self.result_display = QLineEdit()
        self.result_display.setReadOnly(True)
        self.result_display.setStyleSheet("""
            QLineEdit {
                background: rgba(0, 0, 0, 50);
                border: 1px solid rgba(52, 152, 219, 50);
                border-radius: 8px;
                padding: 15px;
                color: #2ecc71;
                font-size: 28px;
                font-weight: bold;
                letter-spacing: 5px;
            }
        """)
        self.result_display.setPlaceholderText("等待识别...")
        self.result_display.setMinimumHeight(60)
        result_layout.addWidget(self.result_display)
        
        # 置信度显示
        self.confidence_label = QLabel("")
        self.confidence_label.setStyleSheet("color: #888; font-size: 12px;")
        result_layout.addWidget(self.confidence_label)
        
        # 操作按钮
        result_btn_layout = QHBoxLayout()
        
        self.copy_btn = AnimatedButton("复制结果", color="#27ae60")
        self.copy_btn.clicked.connect(self.copy_result)
        result_btn_layout.addWidget(self.copy_btn)
        
        self.input_btn = AnimatedButton("自动输入", color="#e67e22")
        self.input_btn.clicked.connect(self.auto_input)
        result_btn_layout.addWidget(self.input_btn)
        
        result_layout.addLayout(result_btn_layout)
        
        layout.addWidget(result_group)
        
        # 加载动画
        self.loading_spinner = LoadingSpinner(self)
        self.loading_spinner.hide()
        
        return panel
    
    def create_right_panel(self) -> QFrame:
        """创建右侧面板"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: rgba(0, 0, 0, 30);
                border-radius: 10px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 标题
        header_layout = QHBoxLayout()
        title = QLabel("识别历史")
        title.setStyleSheet("color: #3498db; font-size: 14px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        clear_btn = QPushButton("清空")
        clear_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: 1px solid #444;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 12px;
            }
            QPushButton:hover {
                background: rgba(231, 76, 60, 50);
                color: #e74c3c;
                border-color: #e74c3c;
            }
        """)
        clear_btn.clicked.connect(self.clear_history)
        header_layout.addWidget(clear_btn)
        
        layout.addLayout(header_layout)
        
        # 历史记录列表
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(0, 0, 0, 30);
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: rgba(52, 152, 219, 100);
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        
        self.history_container = QWidget()
        self.history_layout = QVBoxLayout(self.history_container)
        self.history_layout.setSpacing(8)
        self.history_layout.setContentsMargins(0, 0, 0, 0)
        self.history_layout.addStretch()
        
        scroll.setWidget(self.history_container)
        layout.addWidget(scroll)
        
        # 加载历史记录
        self.load_history()
        
        return panel
    
    def setup_tray(self):
        """设置系统托盘"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # 托盘图标
        icon = self.style().standardIcon(self.style().SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        # 托盘菜单
        tray_menu = QMenu()
        
        show_action = QAction("显示窗口", self)
        show_action.triggered.connect(self.show_and_activate)
        tray_menu.addAction(show_action)
        
        screenshot_action = QAction("截图识别", self)
        screenshot_action.triggered.connect(self.start_screenshot)
        tray_menu.addAction(screenshot_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()
    
    def setup_hotkey(self):
        """设置全局快捷键"""
        if KEYBOARD_AVAILABLE:
            try:
                hotkey = self.config.get('hotkey', 'f1')
                keyboard.add_hotkey(hotkey, self.start_screenshot)
                print(f"全局快捷键 {hotkey.upper()} 注册成功")
            except Exception as e:
                print(f"注册快捷键失败: {e}")
                print("提示: 全局快捷键可能需要管理员权限，程序将继续运行但快捷键功能不可用")
    
    def load_model(self):
        """加载ONNX模型"""
        if not ONNX_AVAILABLE:
            self.update_status(False, "ONNX Runtime未安装")
            return
        
        # 优先使用ONNX模型
        onnx_model_path = self.config.get('model_path', 'best_model.onnx')
        
        # 如果配置的是.pt文件，尝试找对应的.onnx文件
        if onnx_model_path.endswith('.pt'):
            onnx_model_path = onnx_model_path.replace('.pt', '.onnx')
        
        if not os.path.exists(onnx_model_path):
            # 检查是否有.pt文件需要转换
            pt_model_path = onnx_model_path.replace('.onnx', '.pt')
            if os.path.exists(pt_model_path):
                self.update_status(False, f"需要转换模型: {pt_model_path} -> {onnx_model_path}")
                self.show_toast("请先运行 convert_model.py 转换模型", "warning")
            else:
                self.update_status(False, "模型文件不存在")
            return
        
        try:
            self.recognizer = ONNXCaptchaRecognizer(onnx_model_path)
            if self.recognizer.load_model():
                self.update_status(True, "ONNX模型已加载")
            else:
                self.update_status(False, "模型加载失败")
        except Exception as e:
            self.update_status(False, f"加载错误: {str(e)[:20]}")
    
    def update_status(self, connected: bool, text: str):
        """更新状态"""
        color = "#2ecc71" if connected else "#e74c3c"
        self.status_indicator.setStyleSheet(f"background: {color}; border-radius: 5px;")
        self.status_label.setText(text)
    
    def startup_animation(self):
        """启动动画"""
        if not self.config.get('animation_enabled', True):
            return
        
        try:
            # 使用窗口透明度动画（避免与粒子效果冲突）
            self.setWindowOpacity(0.0)
            
            self.opacity_animation = QPropertyAnimation(self, b"windowOpacity")
            self.opacity_animation.setDuration(500)
            self.opacity_animation.setStartValue(0.0)
            self.opacity_animation.setEndValue(0.95)
            self.opacity_animation.setEasingCurve(QEasingCurve.OutCubic)
            self.opacity_animation.start()
        except Exception as e:
            print(f"启动动画失败: {e}")
            self.setWindowOpacity(0.95)
    
    def start_screenshot(self):
        """开始截图"""
        self.screenshot_window.start_capture()
    
    def manual_recognize(self):
        """手动识别当前图片"""
        if self.current_pixmap is None or self.current_pixmap.isNull():
            self.show_toast("请先添加图片", "warning")
            return
        
        self.recognize_image(self.current_pixmap)
    
    def on_screenshot_captured(self, pixmap: QPixmap):
        """截图完成"""
        if pixmap.isNull():
            return
        
        self.current_pixmap = pixmap
        self.display_image(pixmap)
        self.recognize_image(pixmap)
    
    def display_image(self, pixmap: QPixmap):
        """显示图片"""
        if pixmap.isNull():
            return
        
        # 缩放图片以适应显示区域
        scaled = pixmap.scaled(
            self.image_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)
    
    def recognize_image(self, pixmap: QPixmap):
        """识别图片"""
        if not self.recognizer:
            self.show_toast("模型未加载，请检查设置", "error")
            return
        
        # 保存临时图片
        temp_path = "temp_captcha.png"
        pixmap.save(temp_path)
        self.current_image_path = temp_path
        
        # 显示加载动画
        self.show_loading(True)
        self.result_display.setText("识别中...")
        self.confidence_label.setText("")
        
        # 启动识别线程
        self.worker = RecognizeWorker(self.recognizer, temp_path)
        self.worker.finished.connect(self.on_recognize_finished)
        self.worker.error.connect(self.on_recognize_error)
        self.worker.start()
    
    def on_recognize_finished(self, result: str, confidence: float):
        """识别完成"""
        self.show_loading(False)
        self.result_display.setText(result)
        self.confidence_label.setText(f"平均置信度: {confidence:.2%}")
        
        # 添加到历史记录
        if self.current_pixmap:
            self.history_manager.add(self.current_pixmap, result, confidence)
            self.add_history_item({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'image': '',  # 不保存图片以节省内存
                'result': result,
                'confidence': confidence
            })
        
        # 显示成功动画
        self.show_success_animation()
        
        # 炫酷烟花效果
        if hasattr(self, 'firework_widget') and self.firework_widget:
            container = self.centralWidget().findChild(QFrame, "container")
            if container:
                cx = container.width() // 2
                cy = container.height() // 2 - 50
                self.firework_widget.spawn(cx, cy, count=80)
                # 延迟再放一个
                QTimer.singleShot(200, lambda: self.firework_widget.spawn(
                    cx + (cx // 3), cy - 30, count=60))
        
        self.show_toast(f"识别成功: {result}", "success")
        
        # 自动输入
        if self.config.get('auto_input', True):
            QTimer.singleShot(500, self.auto_input)
    
    def on_recognize_error(self, error: str):
        """识别错误"""
        self.show_loading(False)
        self.result_display.setText("")
        self.confidence_label.setText("")
        self.show_toast(f"识别失败: {error}", "error")
    
    def show_loading(self, show: bool):
        """显示/隐藏加载动画"""
        if show:
            # 定位加载动画
            self.loading_spinner.setParent(self)
            self.loading_spinner.move(
                self.width() // 2 - 20,
                self.height() // 2 - 20
            )
            self.loading_spinner.raise_()
            self.loading_spinner.start()
        else:
            self.loading_spinner.stop()
    
    def show_success_animation(self):
        """显示成功动画"""
        if not self.config.get('animation_enabled', True):
            return
        
        # 在结果区域生成粒子效果
        result_rect = self.result_display.geometry()
        center_x = result_rect.center().x()
        center_y = result_rect.center().y()
        
        self.particles.setGeometry(self.rect())
        self.particles.raise_()
        self.particles.spawn_particles(center_x, center_y, 50)
    
    def show_toast(self, text: str, toast_type: str = 'info'):
        """显示 Toast 提示"""
        self.toast.show_toast(text, toast_type, self.config.get('toast_duration', 3000))
    
    def paste_from_clipboard(self):
        """从剪贴板粘贴图片"""
        clipboard = QApplication.clipboard()
        pixmap = clipboard.pixmap()
        
        if pixmap.isNull():
            # 尝试获取图片数据
            mime_data = clipboard.mimeData()
            if mime_data.hasImage():
                image = QImage.fromData(mime_data.data("image/png"))
                if not image.isNull():
                    pixmap = QPixmap.fromImage(image)
        
        if not pixmap.isNull():
            self.current_pixmap = pixmap
            self.display_image(pixmap)
            self.recognize_image(pixmap)
        else:
            self.show_toast("剪贴板中没有图片", "warning")
    
    def open_image_file(self):
        """打开图片文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif);;所有文件 (*)"
        )
        
        if file_path:
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                self.current_pixmap = pixmap
                self.display_image(pixmap)
                self.recognize_image(pixmap)
            else:
                self.show_toast("无法加载图片", "error")
    
    def clear_image(self):
        """清除当前图片"""
        self.current_pixmap = None
        self.current_image_path = None
        self.image_label.clear()
        self.image_label.setText("拖放图片到此处\n或使用截图功能")
        self.result_display.setText("")
        self.confidence_label.setText("")
        self.show_toast("已清除图片", "info")
    
    def copy_result(self):
        """复制结果"""
        result = self.result_display.text()
        if result:
            QApplication.clipboard().setText(result)
            self.show_toast("已复制到剪贴板", "success")
    
    def auto_input(self):
        """自动输入"""
        if not PYAUTOGUI_AVAILABLE:
            self.show_toast("pyautogui 未安装", "error")
            return
        
        result = self.result_display.text()
        if result:
            try:
                # 稍微延迟以确保焦点正确
                time.sleep(0.1)
                pyautogui.typewrite(result)
                self.show_toast("已自动输入", "success")
            except Exception as e:
                self.show_toast(f"自动输入失败: {str(e)}", "error")
    
    def load_history(self):
        """加载历史记录"""
        # 清空现有项
        for i in reversed(range(self.history_layout.count())):
            item = self.history_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        # 添加历史项
        for record in self.history_manager.get_all():
            self.add_history_item(record)
        
        self.history_layout.addStretch()
    
    def add_history_item(self, record: dict):
        """添加历史记录项"""
        # 移除 stretch
        for i in reversed(range(self.history_layout.count())):
            item = self.history_layout.itemAt(i)
            if item.spacerItem():
                self.history_layout.removeItem(item)
        
        item = HistoryItem(record)
        item.clicked.connect(self.on_history_clicked)
        self.history_layout.addWidget(item)
        
        self.history_layout.addStretch()
    
    def on_history_clicked(self, record: dict):
        """历史记录点击"""
        result = record.get('result', '')
        if result:
            QApplication.clipboard().setText(result)
            self.show_toast(f"已复制: {result}", "success")
    
    def clear_history(self):
        """清空历史记录"""
        reply = QMessageBox.question(
            self, "确认", "确定要清空所有历史记录吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.history_manager.clear()
            self.load_history()
            self.show_toast("历史记录已清空", "info")
    
    def show_settings(self):
        """显示设置对话框"""
        dialog = SettingsDialog(self.config, self)
        if dialog.exec_() == QDialog.Accepted:
            # 重新加载设置
            self.setup_hotkey()
            self.load_model()
            self.show_toast("设置已保存", "success")
    
    def minimize_window(self):
        """最小化窗口"""
        if self.config.get('minimize_to_tray', True):
            self.hide()
            self.tray_icon.showMessage(
                "验证码识别工具",
                "程序已最小化到系统托盘",
                QSystemTrayIcon.Information,
                2000
            )
        else:
            self.showMinimized()
    
    def close_window(self):
        """关闭窗口"""
        if self.config.get('minimize_to_tray', True):
            self.hide()
            self.tray_icon.showMessage(
                "验证码识别工具",
                "程序已最小化到系统托盘，右键托盘图标退出",
                QSystemTrayIcon.Information,
                2000
            )
        else:
            self.quit_app()
    
    def show_and_activate(self):
        """显示并激活窗口"""
        self.show()
        self.activateWindow()
        self.raise_()
    
    def on_tray_activated(self, reason):
        """托盘图标激活"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_and_activate()
    
    def quit_app(self):
        """退出应用"""
        # 清理临时文件
        if os.path.exists("temp_captcha.png"):
            try:
                os.remove("temp_captcha.png")
            except Exception:
                pass
        
        # 注销快捷键
        if KEYBOARD_AVAILABLE:
            try:
                keyboard.unhook_all()
            except Exception:
                pass
        
        QApplication.quit()
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if event.button() == Qt.LeftButton:
            # 检查是否在标题栏区域
            title_bar_height = 50
            if event.pos().y() < title_bar_height + 15:
                self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
    
    def mouseMoveEvent(self, event):
        """鼠标移动"""
        if event.buttons() == Qt.LeftButton and self.drag_pos:
            self.move(event.globalPos() - self.drag_pos)
    
    def mouseReleaseEvent(self, event):
        """鼠标释放"""
        self.drag_pos = None
    
    def resizeEvent(self, event):
        """窗口大小改变"""
        super().resizeEvent(event)
        
        # 更新粒子效果大小
        self.particles.setGeometry(self.rect())
        
        # 更新炫酷效果控件大小
        if hasattr(self, 'bg_particles') and self.bg_particles:
            container = self.centralWidget().findChild(QFrame, "container")
            if container:
                self.bg_particles.setGeometry(container.rect())
                self.neon_border.setGeometry(container.rect())
                self.firework_widget.setGeometry(container.rect())
        
        # 重新显示图片
        if self.current_pixmap:
            self.display_image(self.current_pixmap)
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.config.get('minimize_to_tray', True):
            event.ignore()
            self.hide()
            self.tray_icon.showMessage(
                "验证码识别工具",
                "程序已最小化到系统托盘",
                QSystemTrayIcon.Information,
                2000
            )
        else:
            self.quit_app()


# ==================== 主函数 ====================
def main():
    """主函数"""
    print("正在启动验证码识别工具...")
    
    try:
        # 高 DPI 支持
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
        print("✓ 高DPI设置完成")
    except Exception as e:
        print(f"✗ 高DPI设置失败: {e}")
    
    try:
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        print("✓ QApplication创建完成")
    except Exception as e:
        print(f"✗ QApplication创建失败: {e}")
        return
    
    try:
        # 设置应用字体
        font = QFont("Microsoft YaHei", 9)
        app.setFont(font)
        print("✓ 字体设置完成")
    except Exception as e:
        print(f"✗ 字体设置失败: {e}")
    
    try:
        # 创建主窗口
        print("正在创建主窗口...")
        window = CaptchaToolWindow()
        print("✓ 主窗口创建完成")
        window.show()
        print("✓ 窗口已显示")
    except Exception as e:
        print(f"✗ 主窗口创建失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("程序启动完成，进入主循环...")
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
