import numpy as np
import unittest
from unittest.mock import patch
from stereo_vision import DepthProcessor

class TestDepthProcessor(unittest.TestCase):
    def setUp(self):
        # Mock Q matrix for 3D reprojecting
        self.Q = np.array([
            [1, 0, 0, -1],
            [0, 1, 0, -1],
            [0, 0, 0, 0],
            [0, 0, 1, 0]
        ], dtype=np.float32)

        self.depth_processor = DepthProcessor(self.Q)
        # Mock disparity map
        self.disparity_map = np.array([
            [1, 2, 3],
            [4, 5, 6],
            [7, 8, 9]
        ], dtype=np.float32)
        # Mock points3D
        self.points3D = np.array([[[0, 0, 5], [0, 3.2, 10]], [[4, 6.2, 15.41], [2.35, 1, 20]]], dtype=np.float32)
        self.point3D_bigger = np.array([
    [[1, 1, 2], [2, 1, 3], [3, 1, 4], [4, 1, 5], [5, 1, 6]],
    [[1, 2, 3], [2, 2, 4], [3, 2, 5], [4, 2, 6], [5, 2, 7]],
    [[1, 3, 4], [2, 3, 5], [3, 3, 6], [4, 3, 7], [5, 3, 8]],
    [[1, 4, 5], [2, 4, 6], [3, 4, 7], [4, 4, 8], [5, 4, 9]],
    [[1, 5, 6], [2, 5, 7], [3, 5, 8], [4, 5, 9], [5, 5, 10]]], dtype=np.float32)


    @patch("cv2.reprojectImageTo3D")
    def test_init_3D_points_map(self, mock_reproject):
        mock_reproject.return_value = np.zeros((3, 3, 3), dtype=np.float32)
        self.depth_processor.init_3D_points_map(self.disparity_map)
        self.assertIsNotNone(self.depth_processor.points3D)
        self.check_arguments(mock_reproject.call_args_list[0].args, self.disparity_map, self.Q)

    def test_depth_at_point(self):
        # Test invalid cases here
        self.depth_processor.points3D = None
        with self.assertRaises(AttributeError):
            _ = self.depth_processor.depth_at_point(1, 2)
        self.depth_processor.points3D = self.points3D
        with self.assertRaises(ValueError):
            _ = self.depth_processor.depth_at_point(3, 3) # This is out of bounds and should raise a value error

        # Test valid cases here
        depth1 = self.depth_processor.depth_at_point(1, 1)
        depth2 = self.depth_processor.depth_at_point(2, 1)
        depth3 = self.depth_processor.depth_at_point(1, 2)
        self.assertEqual(depth1, 0.5)
        self.assertEqual(depth2, 1.0)
        self.assertAlmostEqual(depth3, 1.54, places=2)

    def test_mean_depth_at_region(self):
        # Test invalid cases here
        self.depth_processor.points3D = None
        with self.assertRaises(AttributeError):
            _ = self.depth_processor.mean_depth_at_region(1, 2, 2, 2)
        self.depth_processor.points3D = self.points3D
        with self.assertRaises(ValueError):
            _ = self.depth_processor.mean_depth_at_region(1, 1, 3, 3)

        # Test valid cases here
        # Use a slightly bigger points3D for testing regional depth
        self.depth_processor.points3D = self.point3D_bigger
        mean_depth1 = self.depth_processor.mean_depth_at_region(1, 1, 3, 2)
        mean_depth2 = self.depth_processor.mean_depth_at_region(2, 1, 1, 4)
        mean_depth3 = self.depth_processor.mean_depth_at_region(3, 3, 3, 3)
        self.assertEqual(mean_depth1, 3.5)
        self.assertEqual(mean_depth2, 4.5)
        self.assertEqual(mean_depth3, 8)

    def test_get_3D_points_map(self):
        # Test invalid case here
        self.depth_processor.points3D = None
        with self.assertRaises(AttributeError):
            _ = self.depth_processor.get_3D_points_map()

        # Test valid case here
        self.depth_processor.points3D = self.points3D
        points3D = self.depth_processor.get_3D_points_map()
        np.testing.assert_array_equal(points3D, self.depth_processor.points3D)

    # Function for testing arguments with expected arguments, useful when dealing with numpy arrays
    def check_arguments(self, arguments, *expected):
        for arg, exp in zip(arguments, expected):
            if isinstance(arg, np.ndarray):
                np.testing.assert_array_equal(arg, exp)
            else:
                self.assertEqual(arg, exp)

if __name__ == '__main__':
    unittest.main()