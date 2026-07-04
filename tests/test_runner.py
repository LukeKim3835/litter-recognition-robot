import os

os.environ["OPENCV_LOG_LEVEL"] = "ERROR"
os.environ["CV_IO_ENABLE_OPENEXR"] = "1"  # Optional: Disable GUI backend

import unittest

# Discover and run tests
loader = unittest.TestLoader()
suite = loader.discover('tests')

runner = unittest.TextTestRunner()
runner.run(suite)