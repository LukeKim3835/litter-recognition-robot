import os
import cv2

# Disable OpenCL and multithreading
cv2.ocl.setUseOpenCL(False)
cv2.setNumThreads(0)

# Force OpenCV to use a non-GUI backend
os.environ["QT_QPA_PLATFORM"] = "offscreen"
