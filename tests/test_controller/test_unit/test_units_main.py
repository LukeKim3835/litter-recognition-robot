import sys
import os
from pathlib import Path

import unittest
from unittest.mock import patch
import numpy as np

from controller import main_straight_line as c_main


class TestMain(unittest.TestCase):
    # Unit Testing
    def __init__(self, methodName: str = "runTest") -> None:
        super().__init__(methodName)
        self.t_utils = TestUtils()
        if self.t_utils.is_running_in_ci():
            self.pt_path = "litter_analysis/yolo_taco_model.pt"
        else:
            self.pt_path = str(self.t_utils.get_project_root())
        
        self.manager = c_main.SystemManager(self.pt_path, send_stream=False)
        self.t_utils.set_manager(self.manager, self)

    def test_parse_arguments_default_output_dir(self):
        # Test that arguments are parsed correctly with default output directory.
        test_args = ["main.py", "--recalibrate"]
        default_dir = "../data/runs/detect/exp"
        self.t_utils.patch_recalibrate(test_args, True, default_dir)
        test_args.pop() # Remove recalibrate and test again.
        self.t_utils.patch_recalibrate(test_args, False, default_dir)

    def test_parse_arguments_custom_output_dir(self):
        # Test that arguments are parsed correctly with custom output directory.
        test_args = ["main.py", "--output_dir", "./test_dir", "--recalibrate"]
        self.t_utils.patch_recalibrate(test_args, True, "./test_dir")
        test_args.pop() # Remove recalibrate and test again.
        self.t_utils.patch_recalibrate(test_args, False, "./test_dir")

    def test_get_optimal_bbox(self):
        # Test the optimal bounding box logic
        bbox1 = {"midpoint": (), "depth": 10}
        bbox2 = {"midpoint": (), "depth": 5}
        optimal_bbox = self.manager.get_optimal_bbox(bbox1, bbox2)
        # Assert that the optimal bbox is the one with the smallest value.
        self.assertEqual(optimal_bbox, bbox2)

        optimal_bbox = self.manager.get_optimal_bbox(bbox1, bbox2, False)
        # Assert that the optimal bbox is the one with the largest value.
        self.assertEqual(optimal_bbox, bbox1)

    def test_get_3d_coordinates(self):
        try:
            self.manager.setup_cameras()
        except ValueError as e:
            print("Cameras unavailable: ", e)
            return
        
        # Mock the left_mtx matrix in frame_processor
        self.manager.frame_processor.left_mtx = np.array([
            [1000, 0, 320],  # fx, 0, cx_camera
            [0, 1000, 240],  # 0, fy, cy_camera
            [0, 0, 1]        # Homogeneous coordinates row
        ])
        # Define test parameters.
        cx, cy, depth = 350, 270, 500  # Example coordinates and depth.
        fx = self.manager.frame_processor.left_mtx[0, 0]
        fy = self.manager.frame_processor.left_mtx[1, 1]
        cx_camera = self.manager.frame_processor.left_mtx[0, 2]
        cy_camera = self.manager.frame_processor.left_mtx[1, 2]

         # Calculate expected 3D coordinates.
        expected_X = (cx - cx_camera) * depth / fx
        expected_Y = (cy - cy_camera) * depth / fy
        expected_Z = depth

        # Call the method.
        result_X, result_Y, result_Z = self.manager.get_3d_coordinates(cx, cy)

        # Assert results match expected values (to 5 decimal places).
        self.assertAlmostEqual(result_X, expected_X, places=5)
        self.assertAlmostEqual(result_Y, expected_Y, places=5)
        self.assertAlmostEqual(result_Z, expected_Z, places=5)


class TestUtils:
    def set_manager(self, manager, test_main):
        self.manager = manager
        self.test_main = test_main

    def patch_recalibrate(self, test_args, recalibrate, output_dir):
        with patch.object(sys, 'argv', test_args):
            args = self.manager.parse_arguments()
            self.test_main.assertEqual(args.output_dir, output_dir)
            self.test_main.assertEqual(args.recalibrate, recalibrate)
    
    def is_running_in_ci(self):
        # Check for common CI environment variables
        return any(var in os.environ for var in ['CI', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME'])
    
    def get_project_root(self) -> Path:
        current_path = Path(os.getcwd()).resolve()  # Start from the current file's directory.
        # Continue loop until example root level files/directories found.
        while not (current_path / 'requirements.txt').exists() and not (current_path / 'controller').exists():
            current_path = current_path.parent  # Go up one level
            if current_path == current_path.parent:  # If we've reached the root (no parent)
                raise FileNotFoundError("Project root not found.")
        return Path(current_path.parent).resolve()


if __name__ == "__main__":
    unittest.main()