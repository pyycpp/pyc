import sys
print("Python:", sys.version)

# 模拟 captcha_tool.py 的完整导入顺序
print("\n[1] 基础库...")
import os, sys, json, base64, time
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from io import BytesIO

print("\n[2] PyQt5...")
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QTextEdit, QScrollArea, QFrame, QSystemTrayIcon, QMenu, QAction, QDialog, QFileDialog, QCheckBox, QSpinBox, QGroupBox, QGridLayout, QGraphicsDropShadowEffect, QGraphicsOpacityEffect, QSizePolicy, QMessageBox, QShortcut, QListWidget, QListWidgetItem
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize, QRect, pyqtSignal, QThread, QObject, QEvent, QParallelAnimationGroup, QSequentialAnimationGroup
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush, QLinearGradient, QRadialGradient, QPainterPath, QPixmap, QIcon, QCursor, QFontDatabase, QKeySequence, QPalette, QImage
app = QApplication([])
print("    ✓ PyQt5 OK")

print("\n[3] numpy...")
import numpy as np
print("    ✓ numpy:", np.__version__)

print("\n[4] 可选库 (pyautogui)...")
try:
    import pyautogui
    print("    ✓ pyautogui OK")
except:
    print("    - pyautogui not available")

print("\n[5] 可选库 (keyboard)...")
try:
    import keyboard
    print("    ✓ keyboard OK")
except:
    print("    - keyboard not available")

print("\n[6] PIL...")
from PIL import ImageGrab, Image
print("    ✓ PIL OK")

print("\n[7] onnxruntime...")
try:
    import onnxruntime as ort
    print("    ✓ ONNX Runtime:", ort.__version__)
except Exception as e:
    print("    ✗ Error:", e)

print("\n[8] onnx_recognizer...")
try:
    from onnx_recognizer import ONNXCaptchaRecognizer
    print("    ✓ ONNX Recognizer OK")
except Exception as e:
    print("    ✗ Error:", type(e).__name__, str(e)[:100])
