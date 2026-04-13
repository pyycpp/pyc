import sys
print("Python:", sys.version)

print("\n[1] 导入 numpy...")
import numpy as np
print("    numpy:", np.__version__)

print("\n[2] 尝试导入 onnxruntime...")
try:
    import onnxruntime as ort
    print("    ✓ ONNX Runtime:", ort.__version__)
except Exception as e:
    print("    ✗ Error:", e)

print("\n[3] 导入 PyQt5...")
from PyQt5.QtWidgets import QApplication
app = QApplication([])
print("    ✓ PyQt5 OK")

print("\n[4] 再次尝试导入 onnxruntime...")
try:
    import onnxruntime as ort2
    print("    ✓ ONNX Runtime:", ort2.__version__)
except Exception as e:
    print("    ✗ Error:", e)
