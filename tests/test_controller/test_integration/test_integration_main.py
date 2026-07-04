import serial
import random
import os
from pathlib import Path
from queue import Queue

import unittest
from unittest.mock import MagicMock, patch

from controller import main_straight_line as c_main

def get_project_root() -> Path:
    current_path = Path(os.getcwd()).resolve()  # Start from the current file's directory.
    # Continue loop until example root level files/directories found.
    while not (current_path / 'requirements.txt').exists() and not (current_path / 'controller').exists():
        current_path = current_path.parent  # Go up one level
        if current_path == current_path.parent:  # If we've reached the root (no parent)
            raise FileNotFoundError("Project root not found.")
    return Path(current_path.parent).resolve()

def is_running_in_ci():
    # Check for common CI environment variables.
    return any(var in os.environ for var in ['CI', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME'])

class TestMain(unittest.TestCase):
    def setUp(self):
        if is_running_in_ci():
            self.pt_path = "litter_analysis/yolo_taco_model.pt"
        else:
            self.pt_path = str(get_project_root())
        self.manager = c_main.SystemManager(self.pt_path, send_stream=False)
        self.manager.args = MagicMock()
        self.manager.args.visualise_maps = False
    
    def tearDown(self):
        self.manager.shut_down()
        self.manager = c_main.SystemManager(self.pt_path, send_stream=False)
        self.manager.args = MagicMock()
        self.manager.args.visualise_maps = False


    # Integration Testing.
    @patch('robotics.robot_arm.src.raspberry_pi.coordinates_3d.serial_communication.cleanup_serial')  # Mocking the cleanup_serial function
    def test_shut_down(self, mock_cleanup_serial):
        # Create a mock serial object for testing.
        mock_serial = MagicMock(spec=serial.Serial)
        
        # Test 1: Using a valid serial object.
        mock_serial.is_open = True
        self.manager.serial = mock_serial  # Assign the mocked serial to the manager
        self.manager.shut_down()  # Call the shut_down method
        mock_cleanup_serial.assert_called_once_with(mock_serial)  # Check if cleanup_serial was called

        # Test 2: Using an invalid serial object (serial is not open).
        mock_serial.is_open = False
        self.manager.shut_down()  # Call the shut_down method.
        mock_cleanup_serial.assert_called_with(mock_serial)  # Check if cleanup_serial was called again.
        # Since the serial is not open, nothing should happen, but no errors should be thrown.

        # Test 3: Using a null serial object.
        self.manager.serial = None
        self.manager.shut_down()  # Call the shut_down method.
        mock_cleanup_serial.assert_called_with(None)  # Check if cleanup_serial was called with None.
        
        # Test 4: Verifying main processing stops.
        # Assume the mock correctly simulates stopping the process.
        self.manager.process_videos = False  # Stop processing video feeds.
        self.manager.shut_down()  # Call shut_down again.
        self.assertFalse(self.manager.process_videos)  # Ensure that the process_videos flag is False (stopped).

    @patch("controller.main_straight_line.print")  # Example: Mock a function (print) used in main.
    def test_main_block(self, mock_print):
        try:
            c_main.main()  # Call the main function directly.
        except FileNotFoundError as _:
            pass
        
        mock_print.assert_called_once_with("Running...")  # Verify the output.


    def test_process_frame(self):
        # Mock the get_frames method on the actual frame_processor instance.
        with patch.object(self.manager.frame_processor, 'get_frames') as mock_get_frames, \
            patch.object(self.manager, 'robotics_task') as mock_robotics_task, \
            patch.object(self.manager.frame_processor, 'compute_depth_map') as mock_compute_depth_map, \
            patch.object(self.manager.cnn_model, 'predict') as mock_predict:
                mock_compute_depth_map.return_value = "MockDepthMap"
                # Simulate a short processing loop of random length
                for i in range(1, random.randint(1, 20)):
                    self.manager.bbox_buffer = Queue()
                    test_frame_num = random.randint(1, 50)
                    mock_get_frames.return_value = (f"frame{test_frame_num}", f"frame2{test_frame_num + 1}")
                    test_bboxes = [
                        {"midpoint": (random.randint(0, 720), random.randint(0, 720)), "conf": random.uniform(0.1, 1.0)}
                        for _ in range(random.randint(1, 10))
                    ]
                    mock_predict.return_value = test_bboxes

                    self.manager.process_frame()
                    self.assertEqual(mock_get_frames.call_count, i * 2)
                    self.assertEqual(mock_compute_depth_map.call_count, i)
                    self.assertEqual(mock_predict.call_count, i)
                    self.assertEqual(mock_robotics_task.call_count, i)
                    
                    self.assertEqual(self.manager.frames, mock_get_frames.return_value)
                    # with self.manager.bbox_lock:
                    #     self.assertEqual(list(self.manager.bbox_buffer.queue), test_bboxes)

                    self.manager.process_videos = False


if __name__ == "__main__":
    unittest.main()
