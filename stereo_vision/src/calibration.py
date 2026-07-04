import cv2
import numpy as np
import glob
import os
from natsort import natsorted
from .constants import CALIBRATION_PARAMS_PATH, CHESSBOARD_SIZE, SQUARE_SIZE, LEFT_IMAGES_PATH, RIGHT_IMAGES_PATH

# Class containing all operations dealing with camera calibration
class CameraCalibrator:
    # Internally set up all the attributes here which will be set to the constants we defined in constants.py
    def __init__(self, visualise_result=False): 
        self.calibration_params_path = CALIBRATION_PARAMS_PATH
        self.chessboard_size = CHESSBOARD_SIZE
        self.square_size = SQUARE_SIZE
        self.left_images_path = LEFT_IMAGES_PATH
        self.right_images_path = RIGHT_IMAGES_PATH
        self.visualise_result = visualise_result
        self.calibrated = False
        self.R = None
        self.T = None
        self.E = None
        self.F = None
        self.retval = None
        self.left_mtx, self.right_mtx = None, None
        self.left_dist, self.right_dist = None, None
        self.left_ret, self.right_ret = None, None
        self.left_objpoints, self.right_objpoints = None, None
        self.left_imgpoints, self.right_imgpoints = None, None
        self.left_rvecs, self.right_rvecs = None, None
        self.left_tvecs, self.right_tvecs = None, None

    # Method to perform calibration with all the inputted parameters
    def calibrate_cameras(self) -> None:
        self.stereo_calibration()
    
    # Function that will calibrate a single camera based on images of a chess board pattern (PRIVATE METHOD)
    def camera_calibration(self, images_path) -> tuple:
        # Specify a criteria for the corner refining algorithm so it can stop
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_COUNT, 30, 0.001)
        
        # Prepare object points
        objp = np.zeros((self.chessboard_size[0] * self.chessboard_size[1], 3), dtype=np.float32) 
        # Choose all rows but only x y columns of objp. This line produces all the objp that we will use
        objp[:, :2] = np.mgrid[0:self.chessboard_size[0], 0:self.chessboard_size[1]].T.reshape(-1, 2) * self.square_size 

        objpoints = []  # 3D points in real world space
        imgpoints = []  # 2D points in image plane

        image_size = None

        # Read images for calibration   
        images = natsorted(glob.glob(os.path.join(images_path, "*.jpg"))) # Retrieve the files (natsorted() to ensure images are always processed in the same natural order)

        for i, file in enumerate(images):
            image = cv2.imread(file)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) # set colour to gray scale for easier detection of chess board pattern
            ret, corners = cv2.findChessboardCorners(gray, self.chessboard_size, None) # Find the chess board corners.

            # Obtain image size on the last iteration of all images
            if i == len(images) - 1:
                image_size = gray.shape[::-1]

            if ret: # If cv2 finds the chess board corners then append it to the necessary arrays
                corners2 = cv2.cornerSubPix(gray, corners, (5, 5), (-1, 1), criteria)
                objpoints.append(objp)
                imgpoints.append(corners)

                if self.visualise_result:
                    cv2.drawChessboardCorners(image, self.chessboard_size, corners2, ret)
                    cv2.imshow("Chessboard corners", image)
                    cv2.waitKey(1000) # Waits 1000 ms for a key press before moving onto next image
            else:
                raise ValueError(f"ERROR: Could not find chessboard corners within the image {i+1}")

        if image_size is None:
            raise ValueError("ERROR: image_size has not been set up correctly. Please ensure the left and right images directory contain atleast one image!")

        # Calibrate camera
        ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, image_size, None, None)

        cv2.destroyAllWindows()

        return ret, mtx, dist, objpoints, imgpoints, image_size, rvecs, tvecs

    # Perform stereo calibration with both cameras (PRIVATE METHOD)
    def stereo_calibration(self) -> None:
        # Calibrate the left and right cameras
        self.left_ret, self.left_mtx, self.left_dist, self.left_objpoints, self.left_imgpoints, self.left_image_size, self.left_rvecs, self.left_tvecs = self.camera_calibration(self.left_images_path)
        self.right_ret, self.right_mtx, self.right_dist, self.right_objpoints, self.right_imgpoints, self.right_image_size, self.right_rvecs, self.right_tvecs = self.camera_calibration(self.right_images_path)
        print(f"left_mtx {self.left_mtx}, right_mtx {self.right_mtx}, left_dist {self.left_dist}, right_dist {self.right_dist}")
        # These cases shouldn't happen but if they do raise a value error
        if self.left_image_size != self.right_image_size:
            raise ValueError("ERROR: Both left and right images should be the same size!")

        if not np.array_equal(self.left_objpoints, self.right_objpoints):
            raise ValueError(
                "ERROR: Something went wrong, 3D object points should be the same for both the right and the left camera")

        # Get the optimal camera matrices for both the left and the right camera
        self.left_mtx, _ = cv2.getOptimalNewCameraMatrix(self.left_mtx, self.left_dist, self.left_image_size, 1, self.left_image_size)
        self.right_mtx, _ = cv2.getOptimalNewCameraMatrix(self.right_mtx, self.right_dist, self.left_image_size, 1, self.left_image_size)

        flags = cv2.CALIB_USE_INTRINSIC_GUESS + cv2.CALIB_FIX_ASPECT_RATIO + cv2.CALIB_FIX_INTRINSIC # apply the flag using the binary or operator
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

        # Perform stereo calibration on intrinsic and extrinsic parameters from both cameras
        self.retval, self.left_mtx, self.left_dist, self.right_mtx, self.right_dist, self.R, self.T, self.E, self.F = cv2.stereoCalibrate(self.left_objpoints, self.left_imgpoints, self.right_imgpoints, self.left_mtx, self.left_dist, self.right_mtx, self.right_dist, self.left_image_size, flags=flags, criteria=criteria) # perform stereo calibration using both left and right calibrated cameras and then return the instrinsic and extrinsic parameters

        # Set the calibration signal to True
        self.calibrated = True

    # Method to return the stereo calibration score (calibration on both cameras)
    def show_stereo_calibration_score(self) -> None:
        if not self.calibrated:
            raise AttributeError("No calibration score calculated yet! Ensure calibrate_cameras() has been called before calling this method!")


        print(f"RMS (stereo calib): {self.retval}")

    # Method to return the individual calibration score of both cameras (calibration of left and right camera separately_
    def show_individual_calibration_score(self) -> None:
        if not self.calibrated:
            raise AttributeError("No calibration score calculated yet! Ensure calibrate_cameras() has been called before calling this method!")

        # Calculate errors here
        left_mean_error, right_mean_error = self.calculate_error()

        print(f"RMS (left camera): {left_mean_error} and {self.left_ret} (left=manual calculation, right=cv2 calculation)")
        print(f"RMS (right camera): {right_mean_error} and {self.right_ret} (left=manual calculation, right=cv2 calculation)")

    def calculate_error(self) -> tuple:
        left_mean_error, right_mean_error = 0, 0
        for i in range(len(self.left_objpoints)):
            projectedPoint_left, _ = cv2.projectPoints(self.left_objpoints[i], self.left_rvecs[i], self.left_tvecs[i], self.left_mtx, self.left_dist)
            projectedPoint_right, _ = cv2.projectPoints(self.right_objpoints[i], self.right_rvecs[i], self.right_tvecs[i], self.right_mtx, self.right_dist)
            error_left = cv2.norm(self.left_imgpoints[i], projectedPoint_left, cv2.NORM_L2) / len(projectedPoint_left)
            error_right = cv2.norm(self.right_imgpoints[i], projectedPoint_right, cv2.NORM_L2) / len(projectedPoint_right)
            left_mean_error += error_left
            right_mean_error += error_right
        left_mean_error /= len(self.left_objpoints)
        right_mean_error /= len(self.right_objpoints)
        return left_mean_error, right_mean_error

    # Load camera calibration parameters if already stored
    def load_calibration(self) -> tuple:
        if not self.is_saved():
            raise AttributeError("ERROR: No parameters available to load! Please ensure cameras have been calibrated and parameters have been saved atleast once before trying to load!")

        calibration_params = np.load(self.calibration_params_path)
        left_mtx = calibration_params["left_mtx"]
        left_dist = calibration_params["left_dist"]
        right_mtx = calibration_params["right_mtx"]
        right_dist = calibration_params["right_dist"]
        R = calibration_params["R"]
        T = calibration_params["T"]
        E = calibration_params["E"]
        F = calibration_params["F"]

        return left_mtx, left_dist, right_mtx, right_dist, R, T, E, F

    # Save necessary parameters here. Ensure this method is only called once the camera has been calibrated otherwise it will raise an attribute error
    def save_calibration(self) -> None:
        if not self.calibrated:
            raise AttributeError("No parameters available to save. Ensure calibrate_cameras() has been called before calling this method!")

        np.savez(self.calibration_params_path, left_mtx=self.left_mtx, left_dist=self.left_dist, right_mtx=self.right_mtx, right_dist=self.right_dist, R=self.R, T=self.T, E=self.E, F=self.F)

    # Method to check if calibration parameters actually exist (atleast one calibration has been performed before)
    def is_saved(self) -> bool:
        return os.path.exists(self.calibration_params_path)

    # Remove parameters if necessary 
    def remove_calibration(self) -> None:
        if not self.is_saved():
            raise AttributeError("ERROR: No parameters available to remove! Please ensure cameras have been calibrated and parameters have been saved atleast once before trying to remove!")
        
        os.remove(self.calibration_params_path)

if __name__ == "__main__":
    calibrator = CameraCalibrator(visualise_result=True)
    print("Beginning calibration!")
    calibrator.calibrate_cameras()
    print("Calibrating...")
    print("Done! showing calibration scores...")
    calibrator.show_stereo_calibration_score()
    calibrator.show_individual_calibration_score()


