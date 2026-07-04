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

    def test_load_existing_stats(self):
        # Provide sample CSV data.
        sample_data = (
            "total_litter_count,average_inference_time,average_depth_time,"
            "average_robotics_time,average_processing_time,average_confidence\n"
            "5,0.5,0.4,0.6,1.5,0.8\n"
        )
        
        # Write the sample data to the temporary file.
        with open(self.logger.stats_file, mode="w", newline="") as file:
            file.write(sample_data)

        self.logger.load_existing_stats()

        # Assert that stats were loaded correctly.
        self.assertEqual(self.logger.get_total_litter_count(), 5)
        self.assertEqual(self.logger.get_averages()["average_inference_time"], 0.5)
        self.assertEqual(self.logger.get_averages()["average_depth_time"], 0.4)
        self.assertEqual(self.logger.get_averages()["average_robotics_time"], 0.6)
        self.assertEqual(self.logger.get_averages()["average_processing_time"], 1.5)
        self.assertEqual(self.logger.get_averages()["average_confidence"], 0.8)


    def test_update_stats(self):
        # Initialize logger with test data.
        self.logger.total_litter_count = 5
        self.logger.averages = {
            "average_inference_time": 0.5,
            "average_depth_time": 0.4,
            "average_robotics_time": 0.6,
            "average_processing_time": 1.5,
            "average_confidence": 0.8,
        }

        # Sample data to update stats.
        data = {
            "inference_time": 0.6,
            "depth_time": 0.5,
            "robotics_time": 0.7,
            "confidence": 0.85,
        }

        self.logger.update_stats(data)

        # Assert updated stats are calculated correctly.
        self.assertEqual(self.logger.get_total_litter_count(), 6)
        self.assertAlmostEqual(self.logger.get_averages()["average_inference_time"], 0.52, places=2)
        self.assertAlmostEqual(self.logger.get_averages()["average_depth_time"], 0.42, places=2)
        self.assertAlmostEqual(self.logger.get_averages()["average_robotics_time"], 0.62, places=2)
        self.assertAlmostEqual(self.logger.get_averages()["average_processing_time"], 1.55, places=2)
        self.assertAlmostEqual(self.logger.get_averages()["average_confidence"], 0.81, places=2)


    def test_write_stats(self):
        # Set up initial data.
        self.logger.total_litter_count = 9
        self.logger.averages = {
            "average_inference_time": 0.55,
            "average_depth_time": 0.45,
            "average_robotics_time": 0.65,
            "average_processing_time": 1.65,
            "average_confidence": 0.85,
        }

        self.logger.write_stats({})

        # Read the file and check its contents.
        with open(self.logger.stats_file, "r") as file:
            lines = file.readlines()

        # Assert that the first line is the header.
        self.assertEqual(lines[0].strip(), "total_litter_count,average_inference_time,average_depth_time,average_robotics_time,average_processing_time,average_confidence")

        # Assert that the second line contains the correct stats.
        self.assertEqual(lines[1].strip(), "10,0.55,0.45,0.65,1.65,0.85")


if __name__ == "__main__":
    unittest.main()
