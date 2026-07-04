# Make class imports at a package level

# FrameProcessor will be used by main controller functionality and integration tests
from .src.stereo_main import FrameProcessor, SingleFrameProcessor

# Import extra functionality that will the required for the stereo_vision unit tests
from .src.stereo_setup import init_cameras, init_stereo_matcher
from .src.calibration import CameraCalibrator
from .src.rectification import Rectifier
from .src.depth import DepthProcessor

# Import constants for testing
from .src.constants import HEIGHT, WIDTH, FPS, LEFT_IMAGES_PATH

# Enforce the scope of imports that is available
__all__ = ['CameraCalibrator', 'Rectifier', 'FrameProcessor', 'SingleFrameProcessor', 'DepthProcessor', 'init_cameras', 'init_stereo_matcher', 'HEIGHT', 'WIDTH', 'FPS', 'LEFT_IMAGES_PATH']