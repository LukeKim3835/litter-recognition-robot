import cv2
from .constants import HEIGHT, WIDTH, FPS

def init_cameras(left_camera, right_camera=None, height=HEIGHT, width=WIDTH, fps=FPS) -> None:
    left_camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    left_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    left_camera.set(cv2.CAP_PROP_FPS, fps)
    if right_camera is not None:
        right_camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        right_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        right_camera.set(cv2.CAP_PROP_FPS, fps)

def init_stereo_matcher(min_disparity=0, num_disparities=64, block_size=5, P1=None, P2=None, disp12_max_diff=1, uniqueness_ratio=10, speckle_window_size=100, speckle_range=32, pre_filter_cap=31) -> cv2.StereoSGBM:
    # Set the default window_size
    window_size = 7

    # Default value for P1 and P2
    if P1 is None:
        P1=8*3*(window_size**2)
    if P2 is None:
        P2=32*3*(window_size**2)

    stereo = cv2.StereoSGBM_create(
        minDisparity=min_disparity,
        numDisparities=num_disparities,
        blockSize=block_size,
        P1=P1,
        P2=P2,
        disp12MaxDiff=disp12_max_diff,
        uniquenessRatio=uniqueness_ratio,
        speckleWindowSize=speckle_window_size,
        speckleRange=speckle_range,
        preFilterCap=pre_filter_cap,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY
    )
    return stereo
