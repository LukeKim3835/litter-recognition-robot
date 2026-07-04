import unittest
from unittest import mock
import sys
import numpy as np
import os
from pathlib import Path

from controller import main_straight_line as c_main
from stereo_vision.src import calibration

def is_running_in_ci():
    # Check for common CI environment variables
    return any(var in os.environ for var in ['CI', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME'])

def get_project_root() -> Path:
    current_path = Path(os.getcwd()).resolve()  # Start from the current file's directory.
    # Continue loop until example root level files/directories found.
    while not (current_path / 'requirements.txt').exists() and not (current_path / 'controller').exists():
        current_path = current_path.parent  # Go up one level
        if current_path == current_path.parent:  # If we've reached the root (no parent)
            raise FileNotFoundError("Project root not found.")
    return Path(current_path.parent).resolve()

class TestCameraSetupIntegration(unittest.TestCase):
    def setUp(self):
        # Initialize the frame processor and args.
        if is_running_in_ci():
            pt_path = "litter_analysis/models/yolo_taco_model.pt"
        else:
            pt_path = str(get_project_root())
        
        self.processor = c_main.SystemManager(pt_path, send_stream=False)
        self.processor.args = mock.MagicMock()
        self.calibrator = calibration.CameraCalibrator()
        self.processor.args.recalibrate = False # Switch based on test cases.

        try:
            self.processor.setup_cameras()
        except ValueError as e:
            print("Cameras unavailable, skipping tests with error: ", e)
            self.skipTest("Skipping this test because it depends on unavailable hardware in the current environment.")

    @mock.patch('cv2.VideoCapture')
    @mock.patch('stereo_vision.init_cameras')
    @mock.patch('stereo_vision.init_stereo_matcher')
    @mock.patch.object(c_main.SystemManager, 'calibrate_cameras')  # Mock the calibrate_cameras method
    def test_setup_cameras_successful(self, mock_calibrate_cameras, mock_init_matcher, mock_init_cameras, mock_video_capture):
        # Mock successful camera capture initialization.
        mock_video_capture.return_value.isOpened.return_value = True
        
        # Mock the behavior of calibrate_cameras to avoid errors.
        mock_calibrate_cameras.return_value = None
        
        # Call the setup method.
        self.processor.setup_cameras()

        # Assertions.
        mock_video_capture.assert_any_call(self.processor.left_camera_id)
        mock_video_capture.assert_any_call(self.processor.right_camera_id)
        mock_init_cameras.assert_called_once_with(
            self.processor.left_camera,
            self.processor.right_camera,
            self.processor.height,
            self.processor.width,
            self.processor.fps
        )
        # 12, 16, and 15 are common values used for this purpose.
        mock_init_matcher.assert_called_once_with(12, 16, 15)
        
        # Verify state changes.
        self.assertTrue(self.processor.setup_cameras_done)
        self.assertIsNotNone(self.processor.left_camera)
        self.assertIsNotNone(self.processor.right_camera)

    @mock.patch('cv2.VideoCapture')
    def test_setup_cameras_raises_error_when_camera_fails(self, mock_video_capture):
        # Simulate the camera failing to open.
        mock_video_capture.return_value.isOpened.return_value = False

        with self.assertRaises(ValueError):
            self.processor.setup_cameras()

    # @mock.patch('stereo_vision.init_stereo_matcher')
    # @mock.patch.object(c_main.SystemManager, 'setup_cameras')
    # def test_setup_cameras_with_preprocessing(self, mock_setup_cameras, mock_init_matcher):
    #     # Mock setup_preprocessing inside setup_cameras.
    #     mock_setup_preprocessing = mock.Mock()
    #     mock_setup_cameras.return_value = None

    #     # Create a mock instance of SystemManager and assign the mock setup_preprocessing
    #     self.processor.setup_preprocessing = mock_setup_preprocessing

    #     # Call the setup_cameras method.
    #     self.processor.setup_cameras()

    #     # Verify setup_preprocessing was called from setup_cameras.
    #     mock_setup_preprocessing.assert_called_once_with(recalibrate=self.processor.args.recalibrate)

    #     # Verify stereo matcher initialization.
    #     mock_init_matcher.assert_called_once_with(12, 16, 15)

    #     # Assertions on the processor's state.
    #     self.assertTrue(self.processor.setup_cameras_done)
    #     self.assertTrue(self.processor.preprocessing_done)




    def tearDown(self):
        # Remove the calibration file if it exists to clean up after each test.
        if os.path.exists(self.calibrator.calibration_params_path):
            os.remove(self.calibrator.calibration_params_path)

    def test_save_calibration(self):
        # Execute save_calibration, assuming calibrate_cameras was successful.
        self.processor.args.recalibrate = False
        self.calibrator.save_calibration()
        
        # Verify that the calibration file was created.
        self.assertTrue(os.path.exists(self.calibrator.calibration_params_path), 
                        "Calibration file was not created.")
        
        # Load the saved data and verify its contents.
        data = np.load(self.calibrator.calibration_params_path)
        self.assertTrue(np.array_equal(data['left_mtx'], self.calibrator.left_mtx), "Left matrix mismatch")
        self.assertTrue(np.array_equal(data['left_dist'], self.calibrator.left_dist), "Left distortion mismatch")
        self.assertTrue(np.array_equal(data['right_mtx'], self.calibrator.right_mtx), "Right matrix mismatch")
        self.assertTrue(np.array_equal(data['right_dist'], self.calibrator.right_dist), "Right distortion mismatch")
        self.assertTrue(np.array_equal(data['R'], self.calibrator.R), "Rotation matrix mismatch")
        self.assertTrue(np.array_equal(data['T'], self.calibrator.T), "Translation vector mismatch")
        self.assertTrue(np.array_equal(data['E'], self.calibrator.E), "Essential matrix mismatch")
        self.assertTrue(np.array_equal(data['F'], self.calibrator.F), "Fundamental matrix mismatch")

    @mock.patch('stereo_vision.src.calibration.np.load')
    def test_recalibration(self, mock_np_load):
        self.test_save_calibration()
        self.calibrator.args.recalibrate = True
        fake_data = {
            'left_mtx': np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
            'left_dist': np.array([0.1, 0.1, 0, 0, 0]),
            'right_mtx': np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
            'right_dist': np.array([0.1, 0.1, 0, 0, 0]),
            'R': np.eye(3),
            'T': np.array([0.1, 0.1, 0.1]),
            'E': np.eye(3),
            'F': np.eye(3)
        }

        # Configure the mock to return the fake data.
        mock_np_load.return_value = fake_data
        # Save the calibration 
        self.calibrator.save_calibration()

        # Load the newly saved data and verify its contents.
        data = np.load(self.calibrator.calibration_params_path)

        # Assertions to check if data was loaded and used as expected (check if all parameters match).
        self.assertTrue(np.array_equal(data['left_mtx'], fake_data['left_mtx']))
        self.assertTrue(np.array_equal(data['left_dist'], fake_data['left_dist']))
        self.assertTrue(np.array_equal(data['right_mtx'], fake_data['right_mtx']))
        self.assertTrue(np.array_equal(data['right_dist'], fake_data['right_dist']))
        self.assertTrue(np.array_equal(data['R'], fake_data['R']))
        self.assertTrue(np.array_equal(data['T'], fake_data['T']))
        self.assertTrue(np.array_equal(data['E'], fake_data['E']))
        self.assertTrue(np.array_equal(data['F'], fake_data['F']))


if __name__ == '__main__':
    unittest.main()
