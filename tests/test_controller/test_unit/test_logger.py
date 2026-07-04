import unittest
from unittest.mock import mock_open, patch, MagicMock

from controller.logger import Logger

class TestLogger(unittest.TestCase):
    @patch("builtins.open", new_callable=mock_open)
    @patch("csv.writer")
    def test_initialise_csv_creates_file(self, mock_writer, mock_open):
        mock_writer.return_value.writerow = MagicMock()
        logger = Logger()
        mock_open.assert_called_once_with("system_data.csv", "x", newline='')
        mock_writer.return_value.writerow.assert_called_once_with(logger.headers)

    @patch("builtins.open", new_callable=mock_open)
    @patch("csv.DictWriter")
    def test_log_csv_writes_row(self, mock_dict_writer, mock_open):
        mock_writer = mock_dict_writer.return_value
        mock_writer.writerow = MagicMock()
        
        logger = Logger()
        sample_data = {
            "classification": "plastic",
            "confidence": 0.96,
            "litter_count": 2,
            "inference_time": 0.12,
            "depth_time": 0.08,
            "robotics_time": 0.24
        }
        logger.log_csv(sample_data)
        
        mock_open.assert_called_with("system_data.csv", "a", newline='')
        self.assertIn("timestamp", sample_data)
        mock_writer.writerow.assert_called_once_with(sample_data)

    def test_get_headers(self):
        logger = Logger()
        self.assertEqual(logger.get_headers(), logger.headers)
