import unittest
from unittest.mock import patch, MagicMock
import cv2
import numpy as np
import natsort
import glob
import os
from stereo_vision import CameraCalibrator

class TestCalibration(unittest.TestCase):
    def setUp(self):
        # Set up calibrator object for testing
        self.calibrator = CameraCalibrator(visualise_result=True)

        # Set up mock data for testing
        self.criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_COUNT, 30, 0.001)
        self.flags = cv2.CALIB_USE_INTRINSIC_GUESS + cv2.CALIB_FIX_ASPECT_RATIO + cv2.CALIB_FIX_INTRINSIC
        self.calibration_params_path = "/test-calibration-params"
        self.chessboard_size = (3, 3)
        self.square_size = 20
        self.image_size = (10, 10)
        self.images_path = "/test-path"
        self.mtx = np.eye(3)
        self.dist = np.array([0.1, -0.2, 0, 0, 0])
        self.rvecs = np.array([np.array([[0.1], [0.2], [0.3]])])
        self.tvecs = np.array([np.array([[3.1], [1.2], [4.3]])])

        # Mock object and image points
        self.objp = np.zeros((self.chessboard_size[0] * self.chessboard_size[1], 3), dtype=np.float32)
        self.objp[:, :2] = np.mgrid[0:self.chessboard_size[0], 0:self.chessboard_size[1]].T.reshape(-1, 2) * self.square_size
        self.corners = np.array([[1, 1],
                                        [3, 1],
                                        [5, 1],
                                        [7, 1],
                                        [1, 3],
                                        [3, 3],
                                        [5, 5],
                                        [7, 7],
                                        [9, 9]], dtype=np.float32)
        # Convert to numpy array so equality can be tested with np.testing.assert_array_equal()
        self.objpoints = np.array([self.objp], dtype=np.float32)
        self.imgpoints = np.array([self.corners], dtype=np.float32)

    @patch('glob.glob')
    @patch('cv2.imread')
    @patch('cv2.cvtColor')
    @patch('cv2.imshow')
    @patch('cv2.findChessboardCorners')
    @patch('cv2.cornerSubPix')
    @patch('cv2.drawChessboardCorners')
    @patch('cv2.waitKey')
    @patch('cv2.calibrateCamera')
    @patch('cv2.destroyAllWindows')
    def test_camera_calibration(self, mock_destroyAllWindows, mock_calibrateCamera, mock_waitKey, mock_drawChessboardCorners, mock_cornerSubPix, mock_findChessboardCorners, mock_imshow, mock_cvtColor, mock_imread, mock_glob):
        # Set mock function return values here
        mock_imread.return_value = np.eye(10) # mock a 10 by 10 image
        mock_cvtColor.return_value = np.eye(10)
        mock_findChessboardCorners.return_value = False, None
        mock_cornerSubPix.return_value = self.corners
        mock_calibrateCamera.return_value = 1, self.mtx, self.dist, self.rvecs, self.tvecs
        mock_glob.return_value = []

        # Set up the calibrator attributes
        self.calibrator.calibration_params_path = self.calibration_params_path
        self.calibrator.chessboard_size = self.chessboard_size
        self.calibrator.square_size = self.square_size

        # Test invalid cases here
        with self.assertRaises(ValueError):
            _ = self.calibrator.camera_calibration(self.images_path)

        mock_glob.return_value = ["image-test-1.jpg"]
        with self.assertRaises(ValueError):
            _ = self.calibrator.camera_calibration(self.images_path)

        # Perform calibration here
        mock_findChessboardCorners.return_value = True, self.corners
        ret_out, mtx_out, dist_out, objpoints_out, imgpoints_out, image_size_out, rvecs_out, tvecs_out = self.calibrator.camera_calibration(self.images_path)

        # Test valid cases here (test all function calls and return values)
        self.check_arguments(mock_imread.call_args_list[0].args, "image-test-1.jpg")
        self.check_arguments(mock_cvtColor.call_args_list[0].args, np.eye(10))
        self.check_arguments(mock_findChessboardCorners.call_args_list[0].args, np.eye(10), self.chessboard_size, None)
        self.check_arguments(mock_cornerSubPix.call_args_list[0].args, np.eye(10), self.corners, (5, 5), (-1, 1), self.criteria)
        self.check_arguments(mock_calibrateCamera.call_args_list[0].args, self.objpoints, self.imgpoints, self.image_size, None, None)
        self.check_arguments(mock_drawChessboardCorners.call_args_list[0].args, np.eye(10), self.chessboard_size, self.corners, True)
        self.check_arguments(mock_imshow.call_args_list[0].args, "Chessboard corners", np.eye(10))
        self.check_arguments(mock_waitKey.call_args_list[0].args, 1000)
        mock_destroyAllWindows.assert_called_once()
        self.assertEqual(ret_out, 1)
        self.assertEqual(image_size_out, self.image_size)
        np.testing.assert_array_equal(mtx_out, self.mtx)
        np.testing.assert_array_equal(dist_out, self.dist)
        np.testing.assert_array_equal(objpoints_out, self.objpoints)
        np.testing.assert_array_equal(imgpoints_out, self.imgpoints)
        np.testing.assert_array_equal(rvecs_out[0], self.rvecs[0])
        np.testing.assert_array_equal(tvecs_out[0], self.tvecs[0])

    @patch.object(CameraCalibrator, 'camera_calibration')
    @patch('cv2.getOptimalNewCameraMatrix')
    @patch('cv2.stereoCalibrate')
    def test_stereo_calibration(self, mock_stereo_calibrate, mock_optimal_camera_matrix, mock_camera_calibration):
        mock_camera_calibration.return_value = (1, self.mtx, self.dist, self.objpoints, self.imgpoints, self.image_size, self.rvecs, self.tvecs)
        mock_optimal_camera_matrix.side_effect = lambda *args: (args[0], None) # return the camera matrix directly
        mock_stereo_calibrate.return_value = 1, self.mtx, self.dist, self.mtx, self.dist, np.eye(3), np.array([[1], [2.5], [4.1]]), np.eye(3), np.eye(3)

        # Perform stereo calibration
        self.calibrator.left_images_path = self.images_path
        self.calibrator.right_images_path = self.images_path
        self.calibrator.stereo_calibration()

        # Invalid cases are impossible to it is not very necessary to test
        # Valid cases start here
        self.check_arguments(mock_camera_calibration.call_args_list[0].args, self.images_path)
        self.check_arguments(mock_camera_calibration.call_args_list[1].args, self.images_path)
        self.check_arguments(mock_optimal_camera_matrix.call_args_list[0].args, self.mtx, self.dist, self.image_size, 1, self.image_size)
        self.check_arguments(mock_optimal_camera_matrix.call_args_list[1].args, self.mtx, self.dist, self.image_size, 1, self.image_size)
        self.check_arguments(mock_stereo_calibrate.call_args_list[0].args, self.objpoints, self.imgpoints, self.imgpoints, self.mtx, self.dist, self.mtx, self.dist, self.image_size, self.flags, self.criteria)
        self.assertEqual(self.calibrator.left_ret, 1)
        self.assertEqual(self.calibrator.right_ret, 1)
        self.assertEqual(self.calibrator.retval, 1)
        np.testing.assert_array_equal(self.calibrator.left_mtx, self.mtx)
        np.testing.assert_array_equal(self.calibrator.right_mtx, self.mtx)
        np.testing.assert_array_equal(self.calibrator.left_dist, self.dist)
        np.testing.assert_array_equal(self.calibrator.right_dist, self.dist)
        np.testing.assert_array_equal(self.calibrator.R, np.eye(3))
        np.testing.assert_array_equal(self.calibrator.T, np.array([[1], [2.5], [4.1]]))
        np.testing.assert_array_equal(self.calibrator.E, np.eye(3))
        np.testing.assert_array_equal(self.calibrator.F, np.eye(3))
        self.assertTrue(self.calibrator.calibrated)

    # Mock the print statement
    @patch('builtins.print')
    def test_show_stereo_calibration_score(self, mock_print):
        # Test invalid case
        self.calibrator.calibrated = False
        with self.assertRaises(AttributeError):
            self.calibrator.show_stereo_calibration_score()

        # Test valid case
        self.calibrator.calibrated = True
        self.calibrator.retval = 0.463

        # Perform function call here
        self.calibrator.show_stereo_calibration_score()

        mock_print.assert_called_once()
        self.check_arguments(mock_print.call_args_list[0].args, "RMS (stereo calib): 0.463")

    @patch('builtins.print')
    @patch.object(CameraCalibrator, 'calculate_error', return_value=(1.263, 1.472))
    def test_show_individual_calibration_score(self, mock_calculate_error, mock_print):
        # Test invalid case
        self.calibrator.calibrated = False
        with self.assertRaises(AttributeError):
            self.calibrator.show_individual_calibration_score()

        # Test valid case
        self.calibrator.calibrated = True
        self.calibrator.left_ret = 1.025
        self.calibrator.right_ret = 1.624

        # Perform function call here
        self.calibrator.show_individual_calibration_score()

        mock_print.assert_called()
        mock_calculate_error.assert_called_once()
        self.check_arguments(mock_print.call_args_list[0].args, f"RMS (left camera): 1.263 and {self.calibrator.left_ret} (left=manual calculation, right=cv2 calculation)")
        self.check_arguments(mock_print.call_args_list[1].args, f"RMS (right camera): 1.472 and {self.calibrator.right_ret} (left=manual calculation, right=cv2 calculation)")

    @patch.object(CameraCalibrator, 'is_saved')
    def test_load_calibration(self, mock_is_saved):
        # Test invalid case here
        mock_is_saved.return_value = False
        with self.assertRaises(AttributeError):
            _ = self.calibrator.load_calibration()
        mock_is_saved.assert_called_once()

        mock_is_saved.return_value = True
        with patch.object(CameraCalibrator, 'load_calibration') as mock_load:
            mock_load.return_value = self.mtx, self.dist, self.mtx, self.dist, np.eye(3), np.array([[1], [2.5], [4.1]]), np.eye(3), np.eye(3)
            # Performing calibration loading here
            left_mtx, left_dist, right_mtx, right_dist, R, T, E, F = self.calibrator.load_calibration()

            # Test valid case here
            np.testing.assert_array_equal(left_mtx, self.mtx)
            np.testing.assert_array_equal(right_mtx, self.mtx)
            np.testing.assert_array_equal(left_dist, self.dist)
            np.testing.assert_array_equal(right_dist, self.dist)
            np.testing.assert_array_equal(R, np.eye(3))
            np.testing.assert_array_equal(T, np.array([[1], [2.5], [4.1]]))
            np.testing.assert_array_equal(E, np.eye(3))
            np.testing.assert_array_equal(F, np.eye(3))

    @patch('numpy.savez')
    def test_save_calibration(self, mock_numpy_savez):
        # Test invalid case here
        self.calibrator.calibrated = False
        with self.assertRaises(AttributeError):
            self.calibrator.save_calibration()

        # Test valid case here
        self.calibrator.calibrated = True
        self.calibrator.calibration_params_path = self.calibration_params_path
        self.calibrator.left_mtx = self.mtx
        self.calibrator.right_mtx = self.mtx
        self.calibrator.left_dist = self.dist
        self.calibrator.right_dist = self.dist
        self.calibrator.R = np.eye(3)
        self.calibrator.T = np.array([[1], [2.5], [4.1]])
        self.calibrator.E = np.eye(3)
        self.calibrator.F = np.eye(3)
        self.calibrator.save_calibration()
        mock_numpy_savez.assert_called_once()
        self.check_arguments(mock_numpy_savez.call_args_list[0].args, self.calibration_params_path, self.mtx, self.dist, self.mtx, self.dist, np.eye(3), np.array([[1], [2.5], [4.1]]), np.eye(3), np.eye(3))

    @patch('os.remove')
    @patch.object(CameraCalibrator, 'is_saved')
    def test_remove_calibration(self, mock_is_saved, mock_os_remove):
        # Test invalid case here
        mock_is_saved.return_value = False
        with self.assertRaises(AttributeError):
            self.calibrator.remove_calibration()
        mock_is_saved.assert_called_once()

        # Remove calibration here
        mock_is_saved.return_value = True
        self.calibrator.remove_calibration()

        # Test valid case here
        mock_is_saved.assert_called()
        mock_os_remove.assert_called_once()

    # Function for testing arguments with expected arguments, useful when dealing with numpy arrays
    def check_arguments(self, arguments, *expected):
        for arg, exp in zip(arguments, expected):
            if isinstance(arg, np.ndarray):
                np.testing.assert_array_equal(arg, exp)
            elif isinstance(arg, list):  # in the case the output is a list not a numpy array then convert it to a numpy array
                arg = np.array(arg)
                np.testing.assert_array_equal(arg, exp)
            else:
                self.assertEqual(arg, exp)

if __name__ == '__main__':
    unittest.main()