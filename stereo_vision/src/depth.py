import cv2
import numpy as np
from numpy import floating
from typing import Any

class DepthProcessor:
    def __init__(self, Q) -> None:
        # self.focal_length = focal_length
        # self.baseline = baseline
        self.Q = Q
        self.points3D = None

    # Method to produce/update the depth map base
    def init_3D_points_map(self, disparity) -> None:
        disparity = np.array(disparity, dtype=np.float32) # Make a copy of the array and set the type to 32-bit float
        disparity[disparity == 0] = 0.1 # Clean the disparity to prevent division by 0 error
        # self.depth = (self.focal_length * self.baseline) / disparity
        self.points3D = cv2.reprojectImageTo3D(disparity, self.Q) # Reproject disparity into 3D points using the Q matrix
        #print(f"self.points3D: {self.points3D}")

    # Method to extract the depth at a given coordinate. This will be useful for estimating depth to the detected litter
    def depth_at_point(self, cx, cy) -> float:
        #print(f"type(self.points3D): {type(self.points3D)}")
        if self.points3D is None:
            raise AttributeError("ERROR: Please call init_3D_points_map() before calling this method as 3D points have not been initialised yet!")

        if not (0 <= cx <= self.points3D.shape[1] and 0 <= cy <= self.points3D.shape[0]):
            raise ValueError("ERROR: Ensure that the inputted point is within the image dimensions!")

        x_index, y_index = int(cx-1), int(cy-1)
        point = self.points3D[y_index, x_index]
        point_depth = point[2] # the depth will be the z coordinate of the 3D point

        return point_depth / 10 # point_depth is in mm, we expect

    # Provided a region in the image return the median depth
    def mean_depth_at_region(self, cx, cy, w, h) -> floating[Any]:
        if self.points3D is None:
            raise AttributeError("ERROR: Please call init_3D_points_map() before calling this method as 3D points have not been initialised yet!")

        if not (0 <= cx+w-1 <= self.points3D.shape[1] and 0 <= cy+h-1 <= self.points3D.shape[0]):
            raise ValueError("ERROR: Ensure that the inputted region is within the image dimensions!")

        region_depth = []
        for i in range(cy-1, cy+h-1):
            for j in range(cx-1, cx+w-1):
                point = self.points3D[i, j]
                point_depth = point[2]
                region_depth.append(point_depth)

        region_depth = np.array(region_depth, dtype=np.float32) # Convert array into numpy array
        median_depth = np.median(region_depth) # Compute the median depth of the array
        return median_depth

    # Return the 3D points map
    def get_3D_points_map(self) -> np.ndarray:
        if self.points3D is None:
            raise AttributeError(
                "ERROR: Please call init_3D_points_map() before calling this method as 3D points have not been initialised yet!")

        return self.points3D
