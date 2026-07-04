import unittest
import cv2
import numpy as np
from unittest.mock import patch
from stereo_vision import Rectifier

class TestRectification(unittest.TestCase):
    def setUp(self):
        self.rectifier = Rectifier()
        self.width = 640
        self.height = 480

    @patch('cv2.stereoRectify')
    @patch('cv2.initUndistortRectifyMap')
    def test_camera_rectification(self, mock_init_undistort, mock_stereo_rectify):
        # Set up mocked values here
        left_mtx = np.eye(3)  # Mock matrix
        left_dist = np.zeros(5)  # Mock distortion coefficients
        right_mtx = np.eye(3)  # Mock matrix
        right_dist = np.zeros(5)  # Mock distortion coefficients
        R = np.eye(3)  # Mock rotation matrix
        T = np.zeros(3)  # Mock translation vector
        image_size = (self.width, self.height)  # Mock image size
        left_map, right_map = np.zeros((self.width, self.height)), np.zeros((self.width, self.height))

        # Mock the functions by setting their return values
        mock_stereo_rectify.return_value = np.eye(3), np.eye(3), np.eye(3), np.eye(3), np.eye(4), None, None
        mock_init_undistort.return_value = left_map, right_map

        # Perform the rectification here
        self.rectifier.camera_rectification(left_mtx, left_dist, right_mtx, right_dist, R, T, image_size)

        # Assertions of correct parameters during function calls and correct setting of the bool flag
        self.check_arguments(mock_stereo_rectify.call_args_list[0].args, left_mtx, left_dist, right_mtx, right_dist, image_size, R, T)
        self.check_arguments(mock_init_undistort.call_args_list[0].args, left_mtx, left_dist, np.eye(3), np.eye(3), image_size, cv2.CV_32FC1)
        self.check_arguments(mock_init_undistort.call_args_list[1].args, right_mtx, right_dist, np.eye(3), np.eye(3), image_size, cv2.CV_32FC1)
        self.assertTrue(self.rectifier.camera_rectification_done)
        np.testing.assert_array_equal(left_map, self.rectifier.left_map_x)
        np.testing.assert_array_equal(left_map, self.rectifier.left_map_y)
        np.testing.assert_array_equal(right_map, self.rectifier.right_map_x)
        np.testing.assert_array_equal(right_map, self.rectifier.right_map_y)

    @patch('cv2.remap')
    def test_rectify_frame(self, mock_remap):
        # Set up mock data here
        left_frame = np.zeros((480, 640, 3))
        right_frame = np.zeros((480, 640, 3))

        # Mock the function by setting their return values
        mock_remap.return_value = left_frame

        # Perform mock rectification here
        # If pre-rectification setup is not complete an Attribute error should be raised
        self.rectifier.camera_rectification_done = False
        with self.assertRaises(AttributeError):
            _, _ = self.rectifier.rectify_frame(left_frame, right_frame)

        # if pre-rectification is complete then rectification should be completed as expected
        # Set up necessary conditions to rectify the frame
        self.rectifier.camera_rectification_done = True
        self.rectifier.left_map_x = np.zeros((self.width, self.height))
        self.rectifier.left_map_y = np.zeros((self.width, self.height))
        self.rectifier.right_map_x = np.zeros((self.width, self.height))
        self.rectifier.right_map_y = np.zeros((self.width, self.height))

        # Perform parameter assertions and return value assertions here
        rectified_left_frame, rectified_right_frame = self.rectifier.rectify_frame(left_frame, right_frame)
        self.check_arguments(mock_remap.call_args_list[0].args, left_frame, self.rectifier.left_map_x, self.rectifier.left_map_y, cv2.INTER_LANCZOS4)
        self.check_arguments(mock_remap.call_args_list[1].args, right_frame, self.rectifier.right_map_x, self.rectifier.right_map_y, cv2.INTER_LANCZOS4)
        np.testing.assert_array_equal(left_frame, rectified_left_frame)
        np.testing.assert_array_equal(right_frame, rectified_right_frame)

    def test_get_reprojection_matrix(self):
        self.rectifier.camera_rectification_done = False
        with self.assertRaises(AttributeError):
            _ = self.rectifier.get_reprojection_matrix()

        self.rectifier.camera_rectification_done = True
        self.rectifier.Q = np.eye(4)
        Q_out = self.rectifier.get_reprojection_matrix()
        np.testing.assert_array_equal(Q_out, self.rectifier.Q)

    # Function for testing arguments with expected arguments, useful when dealing with numpy arrays
    def check_arguments(self, arguments, *expected):
        for arg, exp in zip(arguments, expected):
            if isinstance(arg, np.ndarray):
                np.testing.assert_array_equal(arg, exp)
            else:
                self.assertEqual(arg, exp)

if __name__ == '__main__':
    unittest.main()