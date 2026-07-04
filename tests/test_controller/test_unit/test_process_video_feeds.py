import random
import os
from pathlib import Path

import unittest
from unittest.mock import MagicMock, Mock, patch

from controller import main_straight_line as c_main

def is_running_in_ci():
    # Check for common CI environment variables.
    return any(var in os.environ for var in ['CI', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME'])

def get_project_root() -> Path:
    current_path = Path(os.getcwd()).resolve()  # Start from the current file's directory.
    # Continue loop until example root level files/directories found.
    while not (current_path / 'requirements.txt').exists() and not (current_path / 'controller').exists():
        current_path = current_path.parent  # Go up one level
        if current_path == current_path.parent:  # If we've reached the root (no parent)
            raise FileNotFoundError("Project root not found.")
    return Path(current_path.parent).resolve()

class TestProcessVideoFeeds(unittest.TestCase):
    # Unit Testing
    def setUp(self):
        if is_running_in_ci():
            self.pt_path = "litter_analysis/yolo_taco_model.pt"
        else:
            self.pt_path = str(get_project_root())
        self.manager = c_main.SystemManager(self.pt_path, send_stream=False)
        self.frame_processor = self.manager.frame_processor
        self.cnn_model = self.manager.cnn_model
        self.process_videos = True
    

        @patch('litter_analysis.main.TacoPredictor.predict')
        @patch.object(self.frame_processor, 'get_frames', return_value=("frame1", "frame2"))
        def test_run_inference(self, mock_predict):
            # Generate a random number of bounding boxes (between 1 and 10, for example) with random values.
            test_bboxes = [
                {"midpoint": (random.randint(0, 720), random.randint(0, 720)), "conf": random.uniform(0.1, 1.0)}
                for _ in range(random.randint(1, 10))
            ]
            mock_predict.return_value = test_bboxes
            self.manager.frames = ("frame1", "frame2")
            with patch.object(self.manager.bbox_condition, 'notify') as mock_notify:
                self.manager.run_inference()
                self.assertTrue(list(self.manager.bbox_buffer.queue) == test_bboxes)
                
                mock_notify.assert_called_once()


if __name__ == "__main__":
    unittest.main()