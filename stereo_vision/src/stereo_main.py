import cv2
import numpy as np
from .stereo_setup import init_cameras, init_stereo_matcher
from .calibration import CameraCalibrator
from .rectification import Rectifier
from .depth import DepthProcessor
from .constants import *

class FrameProcessor:
    def __init__(self, left_camera_id, right_camera_id):
        self.left_camera_id, self.right_camera_id = left_camera_id, right_camera_id
        self.height = HEIGHT
        self.width = WIDTH
        self.fps = FPS
        self.image_size = VIDEO_FEED_IMAGE_SIZE
        self.baseline = BASELINE
        self.setup_cameras_done = False
        self.preprocessing_done = False
        self.compute_depth_done = False
        self.depthProcessor = None
        self.calibrator = None
        self.stereo = None
        self.right_camera, self.left_camera = None, None
        self.rectifier = None
        self.focal_length = None
        self.depth = None
        self.disparity = None
        self.left_frame, self.right_frame = None, None
        self.Q = None

    # Method to deal with camera intialisation
    def setup_cameras(self) -> None:
        # Create camera capture objects
        self.left_camera = cv2.VideoCapture(self.left_camera_id)
        self.left_camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.right_camera = cv2.VideoCapture(self.right_camera_id)
        self.right_camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        # Exit if cameras are not opened
        if not self.left_camera.isOpened() or not self.right_camera.isOpened():
            raise ValueError("ERROR: Unable to open cameras.")

        # Set the cameras width, height and frame rates
        init_cameras(self.left_camera, self.right_camera, self.height, self.width, self.fps)

        # Create stereo matcher object (using SGBM by default)
        self.stereo = init_stereo_matcher(min_disparity=12, num_disparities=16, block_size=15, uniqueness_ratio=15,
                                              speckle_window_size=0, speckle_range=2, pre_filter_cap=63)
        self.setup_cameras_done = True

    def setup_preprocessing(self, recalibrate=False, show_calibration_score=False) -> None:
        # Set up calibrator here
        self.calibrator = CameraCalibrator()
        if not self.calibrator.is_saved() or recalibrate:
           self.calibrator.calibrate_cameras()
           self.calibrator.save_calibration()

        # Show the calibration score if flag is true
        if show_calibration_score:
            self.calibrator.show_stereo_calibration_score()
            self.calibrator.show_individual_calibration_score()

        left_mtx, left_dist, right_mtx, right_dist, R, T, E, F = self.calibrator.load_calibration()

        # Set up rectifier here
        self.rectifier = Rectifier()
        # Set up the rectification parameters here
        self.rectifier.camera_rectification(left_mtx, left_dist, right_mtx, right_dist, R, T, self.image_size)
        # Retrieve the Q matrix here
        self.Q = self.rectifier.get_reprojection_matrix()
        print(f"SHAPE IS {self.Q}")
        # Set up the Depth processor here
        self.depthProcessor = DepthProcessor(self.Q)

        self.preprocessing_done = True

    def read_cameras(self, rectify=True) -> None:
        if not (self.setup_cameras_done and self.preprocessing_done):
            raise AttributeError("ERROR: Please ensure the methods setup_cameras() and setup_preprocessing() have been called before calling this method!")

        ret_left, left_frame = self.left_camera.read()
        ret_right, right_frame = self.right_camera.read()

        # If unable to read either left or right frame break out of the while loop and
        if not ret_left or not ret_right:
            raise ValueError("ERROR: Unable to read frames from cameras.")

        # TODO: CHANGE FOR LATER WHEN CAMERAS START TO WORK
        # left_frame = cv2.flip(left_frame, 1) # Flipping frame because left camera is inverted (This is only happening for webcams)

        if rectify:
            self.left_frame, self.right_frame = self.rectifier.rectify_frame(left_frame, right_frame)
        else:
            self.left_frame = left_frame
            self.right_frame = right_frame

    # method to compute the depth map from a disparity map
    def compute_depth_map(self, visualise_map=True) -> None:
        if not (self.setup_cameras_done and self.preprocessing_done):
            raise AttributeError("ERROR: Please ensure the methods setup_cameras() and setup_preprocessing() have been called before calling this method!")

        # Convert frames to grayscale (needed for stereo matching)
        #print("compute_depth_map.1")
        gray_left = cv2.cvtColor(self.left_frame, cv2.COLOR_BGR2GRAY)
        gray_right = cv2.cvtColor(self.right_frame, cv2.COLOR_BGR2GRAY)
        #print("compute_depth_map.2")


        # Compute disparity map using stereo matching
        self.disparity = self.stereo.compute(gray_left, gray_right)
        #print(f"self.disparity:{self.disparity}")
        #print("compute_depth_map.3")


        # Construct all the 3D points here
        self.depthProcessor.init_3D_points_map(self.disparity)



        # Set the bool flag to true
        self.compute_depth_done = True

        if visualise_map:
            self.__visualise_results()
        #print("end compute_depth_map")
        return self.depthProcessor.points3D

    # Method to visualise the results
    def __visualise_results(self) -> None:
        if not (self.setup_cameras_done and self.preprocessing_done and self.compute_depth_done):
            raise AttributeError("ERROR: Please ensure the methods setup_cameras(), setup_preprocessing() and compute_depth_map() have been called before calling this method!")

        # Normalise disparity map for better visualization
        disparity_map = cv2.normalize(self.disparity, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)

        cv2.imshow('Left Camera', self.left_frame)
        cv2.imshow('Right Camera', self.right_frame)
        cv2.imshow('Disparity Map', disparity_map)

    # Allows the depth to be returned to the main loop when given a coordinate (cx, cy)
    def get_depth_at_point(self, cx, cy) -> float:
        if not self.preprocessing_done:
            raise AttributeError("ERROR: Ensure you call the method setup_preprocessing() before calling this method!")

        return self.depthProcessor.depth_at_point(cx, cy)

    def get_mean_depth_at_region(self, cx, cy, w, h) -> float:
        if not self.preprocessing_done:
            raise AttributeError("ERROR: Ensure you call the method setup_preprocessing() before calling this method!")

        return self.depthProcessor.mean_depth_at_region(cx, cy, w, h)

    def get_3D_point(self, cx, cy) -> np.ndarray:
        if not self.preprocessing_done:
            raise AttributeError("ERROR: Ensure you call the method setup_preprocessing() before calling this method!")

        points_map = self.depthProcessor.get_3D_points_map()
        return points_map[int(cy-1), int(cx-1)]

    # Return the current left and right frame as tuple
    def get_frames(self, read_cameras=True) -> tuple:
        if read_cameras:
            self.read_cameras(rectify=False)
        if self.left_frame is None or self.right_frame is None:
            raise AttributeError("Ensure cameras have been read before calling this method!")

        return self.left_frame, self.right_frame

    # Releasing all the resources
    def release_resources(self, remove_calibration=False) -> None:
        self.left_camera.release()
        self.right_camera.release()
        if remove_calibration:
            self.calibrator.remove_calibration()
        cv2.destroyAllWindows()

# Class for single camera frame processing
class SingleFrameProcessor:
    def __init__(self, camera_id):
        self.camera_id = camera_id
        self.width = WIDTH
        self.height = HEIGHT
        self.fps = FPS
        self.setup_cameras_done = False
        self.frame = None
        self.camera = None
        self.mtx = None

    def setup_camera(self) -> None:
        self.camera = cv2.VideoCapture(self.camera_id)

        if not self.camera.isOpened():
            raise ValueError("ERROR: Unable to open cameras.")

        init_cameras(self.camera, height=self.height, width=self.width, fps=self.fps)
        self.setup_cameras_done = True

    def calibrate_single_camera(self) -> None:
        calibrator = CameraCalibrator()
        _, self.mtx, _, _, _, _, _, _ =  calibrator.camera_calibration(calibrator.left_images_path)

    def read_camera(self) -> None:
        if not self.setup_cameras_done:
            raise AttributeError( "ERROR: Please ensure the method setup_camera() have been called before calling this method!")

        ret_left, self.frame = self.camera.read()

        if not ret_left:
            raise ValueError("ERROR: Unable to read frame from camera.")

    def get_frame(self) -> tuple:
        if self.frame is None:
            raise AttributeError("Ensure cameras have been read before calling this method!")

        return self.frame

    def release_resources(self) -> None:
        self.camera.release()


if __name__ == "__main__":
    frameprocessor = FrameProcessor(0, 2)
    frameprocessor.setup_cameras()
    frameprocessor.setup_preprocessing()
    while True:
        k = cv2.waitKey(1)
        frameprocessor.read_cameras()
        frameprocessor.compute_depth_map(visualise_map=True)
        if k == ord('q'):
            break
    print("Done processing frames!")






