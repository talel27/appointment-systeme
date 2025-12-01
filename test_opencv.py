import sys
print("Python path:", sys.executable)

try:
    import cv2
    print("✅ OpenCV version:", cv2.__version__)
    print("🎉 OpenCV fonctionne !")
except ImportError as e:
    print("❌ Erreur OpenCV:", e)