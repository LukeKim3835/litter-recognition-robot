import unittest
import cv2
from unittest.mock import MagicMock, patch
from stereo_vision import init_cameras, init_stereo_matcher, HEIGHT, WIDTH, FPS

class TestStereoSetup(unittest.TestCase):
    def test_init_cameras(self):
        # Create mock camera objects
        mock_left_camera = MagicMock()
        mock_right_camera = MagicMock()

        # Call the function to test
        init_cameras(mock_left_camera, mock_right_camera, HEIGHT, WIDTH, FPS)

        # Asset methods were called with correct arguments
        mock_left_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        mock_left_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
        mock_left_camera.set.assert_any_call(cv2.CAP_PROP_FPS, FPS)

        mock_right_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        mock_right_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
        mock_right_camera.set.assert_any_call(cv2.CAP_PROP_FPS, FPS)

    @patch('cv2.StereoSGBM_create')  # Mock the StereoSGBM_create method
    def test_init_stereo_matcher(self, MockStereoSGBM_create):
        # Mock the stereo matcher object
        mock_stereo = MagicMock()
        MockStereoSGBM_create.return_value = mock_stereo

        # Call init_stereo_matcher to start testing it
        stereo_matcher = init_stereo_matcher(min_disparity=0, num_disparities=128, block_size=7)

        # Check function call has the correct arguments, including the default values
        MockStereoSGBM_create.assert_called_with(
            minDisparity=0,
            numDisparities=128,
            blockSize=7,
            P1=8*3*(7**2),
            P2=32*3*(7**2),  # Default value for P2, calculated with window_size=7
            disp12MaxDiff=1,
            uniquenessRatio=10,
            speckleWindowSize=100,
            speckleRange=32,
            preFilterCap=31,
            mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY
        )

        # Returned object stereo_matcher from the function call above should be the same as our mocked stereo
        self.assertEqual(stereo_matcher, mock_stereo)

if __name__ == '__main__':
    unittest.main(verbosity=2)