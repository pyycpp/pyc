import sys
print("Python:", sys.version)

print("\n[1] PyQt5 + numpy...")
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt, QTimer
import numpy as np
app = QApplication([])
print("    ✓ OK")

print("\n[2] PIL...")
from PIL import ImageGrab, Image
print("    ✓ OK")

print("\n[3] 测试 pyautogui...")
try:
    import pyautogui
    print("    ✓ pyautogui OK")
    
    print("\n[4] 导入 onnxruntime (after pyautogui)...")
    try:
        import onnxruntime as ort
        print("    ✓ ONNX Runtime:", ort.__version__)
    except Exception as e:
        print("    ✗ Error:", str(e)[:80])
except ImportError:
    print("    - pyautogui not available")

print("\n[5] 重新测试 (不导入pyautogui)...")
# 创建新进程测试
import subprocess
result = subprocess.run([sys.executable, '-c', '''
import numpy as np
from PyQt5.QtWidgets import QApplication
from PIL import ImageGrab, Image
try:
    import onnxruntime as ort
    print("ONNX OK:", ort.__version__)
except Exception as e:
    print("ONNX Error:", e)
'''], capture_output=True, text=True)
print("    结果:", result.stdout.strip())
