from unittest.mock import patch, MagicMock
from pathlib import Path
import unittest
import os

from controller.main_straight_line import SystemManager
from controller.logger import Logger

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

class TestSystemManagerIntegration(unittest.TestCase):
    def setUp(self):
        if is_running_in_ci():
            self.pt_path = "litter_analysis/yolo_taco_model.pt"
        else:
            self.pt_path = str(get_project_root())
        self.manager = SystemManager(self.pt_path, send_stream=False)

    # @patch("controller.logger.Logger.log_csv")
    # @patch("stereo_vision.src.stereo_main.FrameProcessor")
    # @patch("litter_analysis.main.TacoPredictor")
    # def test_process_frame_logs_data(self, mock_predictor, mock_frame_processor, mock_log_csv):
    #     # Mock the dependencies to isolate the logger.
    #     mock_frame_processor_instance = mock_frame_processor.return_value
    #     mock_frame_processor_instance.get_frames.return_value = [MagicMock(), MagicMock()]
    #     mock_frame_processor_instance.compute_depth_map.return_value = MagicMock()
    #     mock_frame_processor_instance.get_depth_at_point.return_value = 4  # Assign a test depth.
    #     mock_frame_processor_instance.get_3D_point.return_value = 2, 6, 8  # Assign test 3D coordinates.
        
    #     mock_predictor_instance = mock_predictor.return_value
    #     mock_predictor_instance.predict.return_value = [
    #         {"midpoint": (50, 50), "conf": 0.9}
    #     ]
        
    #     manager = SystemManager(self.pt_path, mock_frame_processor_instance, mock_predictor_instance)
    #     manager.args = MagicMock(visualise_maps=False)
    #     manager.process_frame()
        
    #     # Assert logger's log_csv() method was called.
    #     mock_log_csv.assert_called_once()
    #     logged_data = mock_log_csv.call_args[0][0]
    #     self.assertIn("timestamp", logged_data)
    #     self.assertIn("classification", logged_data)
    #     self.assertIn("confidence", logged_data)
    #     self.assertIn("litter_count", logged_data)

    #     self.assertEqual(mock_predictor_instance.predict.return_value[0]["conf"], logged_data["confidence"])
    #     self.assertEqual(logged_data["litter_count"], 1)

    @patch("controller.logger.Logger.log_csv")
    def test_process_video_feeds_stops_on_error(self, mock_log_csv):
        self.setUp()
        self.manager.process_frame = MagicMock(side_effect=Exception("Test error"))

        self.manager.process_video_feeds()
        
        self.assertFalse(self.manager.process_videos)
