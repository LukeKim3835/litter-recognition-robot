import cv2
import numpy as np

# Class containing all operations dealing with image rectification
class Rectifier:
    def __init__(self) -> None:
        self.camera_rectification_done = False
        self.right_map_y = None
        self.right_map_x = None
        self.left_map_x = None
        self.left_map_y = None
        self.Q = None

    # Function to determine the rectification matrices such as rotation (R1 and R2) and projection (P1 and P2) 
    def camera_rectification(self, left_mtx, left_dist, right_mtx, right_dist, R, T, image_size) -> None:
        R1, R2, P1, P2, Q, _, _ = cv2.stereoRectify(left_mtx, left_dist, right_mtx, right_dist, image_size, R, T)
        self.Q = Q
        # Produce the rectification maps based on the previous rectification parameters
        self.left_map_x, self.left_map_y = cv2.initUndistortRectifyMap(left_mtx, left_dist, R1, P1, image_size, cv2.CV_32FC1) # cv2.CV_32FC1 map type for accuracy which can be changed to cv2.CV_16SC2 when wanting to switch to performance
        self.right_map_x, self.right_map_y = cv2.initUndistortRectifyMap(right_mtx, right_dist, R2, P2, image_size, cv2.CV_32FC1)
        # Set camera_rectification_done bool to True
        self.camera_rectification_done = True

    # Rectify/remap a left and a right frame based on the rectification matrices and 
    def rectify_frame(self, left_frame, right_frame) -> tuple:
        if not self.camera_rectification_done:
            raise AttributeError("ERROR: Ensure the method camera_rectification() has been called before calling this method!")

        # Remap the frame with the rectification map
        rectified_left_frame = cv2.remap(left_frame, self.left_map_x, self.left_map_y, cv2.INTER_LANCZOS4)
        rectified_right_frame = cv2.remap(right_frame, self.right_map_x, self.right_map_y, cv2.INTER_LANCZOS4)

        return rectified_left_frame, rectified_right_frame

    # Method to return the Q matrix
    def get_reprojection_matrix(self) -> np.ndarray:
        if not self.camera_rectification_done:
            raise AttributeError("ERROR: Ensure the method camera_rectification() has been called before calling this method!")

        return self.Q




