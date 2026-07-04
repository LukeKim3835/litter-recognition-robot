import os

import unittest
from unittest.mock import patch, mock_open, MagicMock

from controller.logger import Logger

class TestLoggerStats(unittest.TestCase):
    def setUp(self):
        self.logger = Logger()
        self.mock_stats_file = "test_statistics.csv"

    def tearDown(self):
        # Clean up: delete the temporary stats file after the test.
        if os.path.exists(self.logger.stats_file):
            os.remove(self.logger.stats_file)


    def test_integration_stats_loading_and_writing(self):
        # Mock the existence of the stats file and its content.

        sample_data = "total_litter_count,average_inference_time,average_depth_time,average_robotics_time,average_processing_time,average_confidence\n"
        sample_data += "10,0.55,0.45,0.65,1.65,0.85\n"

        # Write the sample data to the temporary file.
        with open(self.logger.stats_file, mode="w", newline="") as file:
            file.write(sample_data)

        self.logger.load_existing_stats()

        # Assert stats loaded correctly.
        self.assertEqual(self.logger.get_total_litter_count(), 10)
        self.assertAlmostEqual(self.logger.get_averages()["average_inference_time"], 0.55, places=2)

        # Update stats and write.
        data = {
            "inference_time": 0.6,
            "depth_time": 0.5,
            "robotics_time": 0.7,
            "confidence": 0.9,
        }
        self.logger.write_stats(data)

        # Read the file and check its contents.
        with open(self.logger.stats_file, "r") as file:
            lines = file.readlines()

        # Assert that the first line is the header.
        self.assertEqual(lines[0].strip(), "total_litter_count,average_inference_time,average_depth_time,average_robotics_time,average_processing_time,average_confidence")
        self.assertAlmostEqual(self.logger.get_averages()["average_inference_time"], 0.55, places=2)


if __name__ == "__main__":
    unittest.main()
