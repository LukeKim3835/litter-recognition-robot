import unittest
import numpy as np
import cv2
from unittest.mock import patch, MagicMock
from stereo_vision import FrameProcessor, SingleFrameProcessor, CameraCalibrator, Rectifier, init_cameras, HEIGHT, WIDTH, FPS, LEFT_IMAGES_PATH


class TestFrameProcessor(unittest.TestCase):
    def setUp(self):
        self.frameProcessor = FrameProcessor(0, 1)

    @patch('cv2.VideoCapture')
    @patch('stereo_vision.src.stereo_main.init_cameras')
    @patch('stereo_vision.src.stereo_main.init_stereo_matcher')
    def test_setup_cameras(self, mock_stereo_matcher, mock_init_cameras, mock_video_capture):
        mock_left_camera, mock_right_camera = MagicMock(), MagicMock()
        mock_stereo = MagicMock()
        mock_video_capture.side_effect = lambda arg: mock_left_camera if arg == 0 else mock_right_camera
        mock_stereo_matcher.return_value = mock_stereo

        # Test the invalid case
        mock_left_camera.isOpened.return_value = False
        with self.assertRaises(ValueError):
            self.frameProcessor.setup_cameras()

        # Test valid case
        mock_left_camera.isOpened.return_value = True
        mock_right_camera.isOpened.return_value = True
        self.assertEqual(self.frameProcessor.setup_cameras_done, False) # Assert before method call that the setup flag has been set to False
        self.frameProcessor.setup_cameras()
        mock_init_cameras.assert_called_once_with(mock_left_camera, mock_right_camera, HEIGHT, WIDTH, FPS)
        mock_stereo_matcher.assert_called_once()
        self.assertEqual(self.frameProcessor.setup_cameras_done, True)
        self.assertEqual(self.frameProcessor.stereo, mock_stereo)


    @patch.object(Rectifier, 'get_reprojection_matrix')
    @patch.object(Rectifier, 'camera_rectification')
    @patch.object(CameraCalibrator, 'load_calibration')
    @patch.object(CameraCalibrator, 'show_individual_calibration_score')
    @patch.object(CameraCalibrator, 'show_stereo_calibration_score')
    @patch.object(CameraCalibrator, 'save_calibration')
    @patch.object(CameraCalibrator, 'calibrate_cameras')
    @patch.object(CameraCalibrator, 'is_saved')
    def test_setup_preprocessing(self, mock_is_saved, mock_camera_calibration, mock_save_calibration, mock_show_stereo, mock_show_individual, mock_load_calibration, mock_camera_rectification, mock_get_reprojection_matrix):
        mock_get_reprojection_matrix.return_value = np.eye(4)
        mock_load_calibration.return_value = (np.eye(3), np.array([[1], [2.5], [4.1], [0], [1]]), np.eye(3), np.array([[1], [2.5], [4.1], [0], [1]]), np.eye(3), np.array([[1], [2.5], [4.1]]), np.eye(3), np.eye(3))
        self.frameProcessor.image_size = (HEIGHT, WIDTH)

        # Test no calibration and no calibration score
        mock_is_saved.return_value = True
        self.frameProcessor.setup_preprocessing(recalibrate=False, show_calibration_score=False)
        mock_camera_calibration.assert_not_called()
        mock_save_calibration.assert_not_called()
        mock_show_stereo.assert_not_called()
        mock_show_individual.assert_not_called()
        mock_load_calibration.assert_called_once()
        mock_camera_rectification.assert_called_once()
        mock_get_reprojection_matrix.assert_called_once()

        # Test with calibration and calibration score
        self.frameProcessor.setup_preprocessing(recalibrate=True, show_calibration_score=True)
        # mock_camera_calibration.assert_called_once()
        mock_save_calibration.assert_called_once()
        mock_show_stereo.assert_called_once()
        mock_show_individual.assert_called_once()
        self.check_arguments(mock_camera_rectification.call_args_list[0].args, np.eye(3), np.array([[1], [2.5], [4.1], [0], [1]]), np.eye(3), np.array([[1], [2.5], [4.1], [0], [1]]), np.eye(3), np.array([[1], [2.5], [4.1]]), (HEIGHT, WIDTH))

        # Test requirements for both
        np.testing.assert_array_equal(self.frameProcessor.Q, np.eye(4))
        self.assertEqual(self.frameProcessor.preprocessing_done, True)

    @patch('cv2.flip')
    def test_read_cameras(self, mock_flip):
        mock_flip.side_effect = lambda *arg: arg[0]
        side_effect = lambda left_frame, right_frame: (left_frame, right_frame)
        self.frameProcessor.rectifier = MagicMock()
        self.frameProcessor.rectifier.rectify_frame.side_effect = side_effect
        self.frameProcessor.left_camera = MagicMock()
        self.frameProcessor.right_camera = MagicMock()

        # Test invalid case
        self.frameProcessor.setup_cameras_done = False
        self.frameProcessor.preprocessing_done = False
        with self.assertRaises(AttributeError):
            self.frameProcessor.read_cameras()

        self.frameProcessor.setup_cameras_done = True
        self.frameProcessor.preprocessing_done = True
        self.frameProcessor.left_camera.read.return_value = (False, np.eye(3))
        self.frameProcessor.right_camera.read.return_value = (True, np.eye(3))
        with self.assertRaises(ValueError):
            self.frameProcessor.read_cameras()

        # Test valid case
        self.frameProcessor.setup_cameras_done = True
        self.frameProcessor.preprocessing_done = True
        self.frameProcessor.left_camera.read.return_value = (True, np.eye(3))
        self.frameProcessor.read_cameras()
        self.frameProcessor.rectifier.rectify_frame.assert_called_once()
        self.check_arguments(self.frameProcessor.rectifier.rectify_frame.call_args_list[0].args, np.eye(3), np.eye(3))
        np.testing.assert_array_equal(self.frameProcessor.left_frame, np.eye(3))
        np.testing.assert_array_equal(self.frameProcessor.right_frame, np.eye(3))

    @patch('cv2.cvtColor')
    def test_compute_depth_map(self, mock_cvtColor):
        self.frameProcessor.stereo = MagicMock()
        self.frameProcessor.stereo.compute.return_value = np.eye(3)
        self.frameProcessor.depthProcessor = MagicMock()
        self.frameProcessor.depthProcessor.init_3D_points_map = MagicMock()
        mock_cvtColor.return_value = np.eye(3)
        self.frameProcessor.left_frame, self.frameProcessor.right_frame = np.eye(3), np.eye(3)

        # Test invalid case
        self.frameProcessor.setup_cameras_done = False
        with self.assertRaises(AttributeError):
            self.frameProcessor.compute_depth_map()

        # Test valid case
        self.frameProcessor.setup_cameras_done = True
        self.frameProcessor.preprocessing_done = True
        self.frameProcessor.compute_depth_map()
        self.assertEqual(mock_cvtColor.call_count, 2)
        self.frameProcessor.stereo.compute.assert_called_once()
        self.check_arguments(self.frameProcessor.stereo.compute.call_args_list[0].args, np.eye(3), np.eye(3))
        self.frameProcessor.depthProcessor.init_3D_points_map.assert_called_once()
        self.check_arguments(self.frameProcessor.depthProcessor.init_3D_points_map.call_args_list[0].args, np.eye(3))
        self.assertEqual(self.frameProcessor.compute_depth_done, True)

    def test_get_depth_at_point(self):
        self.frameProcessor.depthProcessor = MagicMock()
        self.frameProcessor.depthProcessor.depth_at_point.return_value = 110

        # Test invalid case
        self.frameProcessor.preprocessing_done = False
        with self.assertRaises(AttributeError):
            self.frameProcessor.get_depth_at_point(1, 1)

        # Test valid case
        self.frameProcessor.preprocessing_done = True
        depth = self.frameProcessor.get_depth_at_point(1, 1)
        self.frameProcessor.depthProcessor.depth_at_point.assert_called_once_with(1, 1)
        self.assertEqual(depth, 110)

    def test_mean_depth_at_region(self):
        self.frameProcessor.depthProcessor = MagicMock()
        self.frameProcessor.depthProcessor.mean_depth_at_region.return_value = 110

        # Test invalid case
        self.frameProcessor.preprocessing_done = False
        with self.assertRaises(AttributeError):
            self.frameProcessor.get_mean_depth_at_region(1, 1, 1, 1)

        # Test valid case
        self.frameProcessor.preprocessing_done = True
        depth = self.frameProcessor.get_mean_depth_at_region(1, 1, 1, 1)
        self.frameProcessor.depthProcessor.mean_depth_at_region.assert_called_once_with(1, 1, 1, 1)
        self.assertEqual(depth, 110)

    def test_get_3D_point(self):
        self.frameProcessor.depthProcessor = MagicMock()
        self.frameProcessor.depthProcessor.get_3D_points_map.return_value = np.array([[[0, 0, 5], [0, 3.2, 10]], [[4, 6.2, 15.41], [2.35, 1, 20]]], dtype=np.float32)

        # Test invalid case
        self.frameProcessor.preprocessing_done = False
        with self.assertRaises(AttributeError):
            self.frameProcessor.get_3D_point(1, 1)

        # Test valid case
        self.frameProcessor.preprocessing_done = True
        point1 = self.frameProcessor.get_3D_point(1, 1)
        self.frameProcessor.depthProcessor.get_3D_points_map.assert_called_once()
        np.testing.assert_array_equal(point1, np.array([0, 0, 5]))
        point2 = self.frameProcessor.get_3D_point(1, 2)
        np.testing.assert_array_equal(point2, np.array([4, 6.2, 15.41], dtype=np.float32))

    def test_get_frames(self):
        # Test invalid case
        self.frameProcessor.left_frame, self.frameProcessor.right_frame = None, None
        with self.assertRaises(AttributeError):
            self.frameProcessor.get_frames()

        # Test valid case
        self.frameProcessor.left_frame, self.frameProcessor.right_frame = np.eye(3), np.eye(3)
        left_out, right_out = self.frameProcessor.get_frames(read_cameras=False)
        np.testing.assert_array_equal(self.frameProcessor.left_frame, left_out)
        np.testing.assert_array_equal(self.frameProcessor.right_frame, right_out)

    @patch('cv2.destroyAllWindows')
    def test_release_resources(self, mock_destroy):
        self.frameProcessor.left_camera, self.frameProcessor.right_camera = MagicMock(), MagicMock()
        self.frameProcessor.calibrator = MagicMock()

        # Test without calibration removal
        self.frameProcessor.release_resources()
        self.frameProcessor.left_camera.release.assert_called_once()
        self.frameProcessor.right_camera.release.assert_called_once()
        self.frameProcessor.calibrator.remove_calibration.assert_not_called()
        mock_destroy.assert_called_once()

        # Test with calibration removal
        self.frameProcessor.release_resources(remove_calibration=True)
        self.frameProcessor.calibrator.remove_calibration.assert_called_once()

    # Function for testing arguments with expected arguments, useful when dealing with numpy arrays
    def check_arguments(self, arguments, *expected):
        for arg, exp in zip(arguments, expected):
            if isinstance(arg, np.ndarray):
                np.testing.assert_array_equal(arg, exp)
            elif isinstance(arg,
                            list):  # in the case the output is a list not a numpy array then convert it to a numpy array
                arg = np.array(arg)
                np.testing.assert_array_equal(arg, exp)
            else:
                self.assertEqual(arg, exp)

class TestSingleFrameProcessor(unittest.TestCase):
    def setUp(self):
        self.frameProcessor = SingleFrameProcessor(0)

    @patch('cv2.VideoCapture')
    @patch('stereo_vision.src.stereo_main.init_cameras')
    def test_setup_cameras(self, mock_init_cameras, mock_video_capture):
        mock_camera = MagicMock()
        mock_video_capture.return_value = mock_camera
        mock_init_cameras.side_effect = init_cameras

        # Test the invalid case
        mock_camera.isOpened.return_value = False
        with self.assertRaises(ValueError):
            self.frameProcessor.setup_camera()

        # Verify the case where camera is actually working
        mock_camera.isOpened.return_value = True
        self.assertEqual(self.frameProcessor.setup_cameras_done, False) # Assert before method call that the setup flag has been set to False
        self.frameProcessor.setup_camera()

        # Verify that the mock camera was passed correctly to init_cameras
        self.assertEqual(mock_camera.set.call_count, 3)  # 3 calls to set for height, width, and fps

        # Verify the exact arguments used to call camera.set (height, width, and fps)
        mock_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
        mock_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        mock_camera.set.assert_any_call(cv2.CAP_PROP_FPS, FPS)
        mock_init_cameras.assert_called_once_with(mock_camera,  height=HEIGHT, width=WIDTH, fps=FPS)
        self.assertEqual(self.frameProcessor.setup_cameras_done, True)

    @patch.object(CameraCalibrator, 'camera_calibration')
    def test_calibration_single_camera(self, mock_camera_calibration):
        mock_camera_calibration.return_value = (None, np.eye(3), None, None, None, None, None, None)
        self.frameProcessor.calibrate_single_camera()
        mock_camera_calibration.assert_called_once_with(LEFT_IMAGES_PATH)
        np.testing.assert_array_equal(self.frameProcessor.mtx, np.eye(3))

    def test_read_camera(self):
        # Test invalid cases here
        self.frameProcessor.setup_cameras_done = False
        with self.assertRaises(AttributeError):
            self.frameProcessor.read_camera()

        self.frameProcessor.setup_cameras_done = True
        self.frameProcessor.camera = MagicMock()
        self.frameProcessor.camera.read.return_value = (False, np.eye(3))
        with self.assertRaises(ValueError):
            self.frameProcessor.read_camera()

        # Test valid case here
        self.frameProcessor.camera.read.return_value = (True, np.eye(3))
        self.frameProcessor.read_camera()
        self.assertEqual(self.frameProcessor.camera.read.call_count, 2)
        np.testing.assert_array_equal(self.frameProcessor.frame, np.eye(3))

    def test_get_frame(self):
        # Test invalid case
        self.frameProcessor.frame = None
        with self.assertRaises(AttributeError):
            _ = self.frameProcessor.get_frame()

        # Test valid case
        self.frameProcessor.frame = np.eye(3)
        ret = self.frameProcessor.get_frame()
        np.testing.assert_array_equal(ret, np.eye(3))

    def test_release_resources(self):
        camera = MagicMock()
        self.frameProcessor.camera = camera
        self.frameProcessor.release_resources()
        camera.release.assert_called_once()

if __name__ == '__main__':
    unittest.main()