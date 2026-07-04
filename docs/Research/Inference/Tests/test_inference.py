import unittest
from unittest.mock import patch, MagicMock
import sys
sys.path.insert(1, '../')
import inference

class TestSum(unittest.TestCase):
    def test_parse_arguments_default_output_dir(self):
        test_args = ["script_name", "image1.jpg", "../images/image2.jpg"]
        with patch.object(sys, 'argv', test_args):
            args = inference.parseArguments()
            self.assertEqual(args.images, ["image1.jpg", "../images/image2.jpg"])
            self.assertEqual(args.output_dir, "./runs/detect/exp")

    def test_parse_arguments_custom_output_dir(self):
        test_args = ["script_name", "image1.jpg", "--output_dir", "./custom_dir"]
        with patch.object(sys, 'argv', test_args):
            args = inference.parseArguments()
            self.assertEqual(args.images, ["image1.jpg"])
            self.assertEqual(args.output_dir, "./custom_dir")

    @patch("torch.hub.load")
    def test_load_model(self, mock_load):
        # Set up the mock return value to mimic a loaded model object.
        mock_model = MagicMock()
        mock_model.conf = 0.05
        mock_load.return_value = mock_model

        model = inference.loadModel()
        
        # Assert torch.hub.load was called with the correct arguments.
        mock_load.assert_called_once_with("ultralytics/yolov5", "custom", path="./runs/train/litter_detection1/weights/best.pt")
        # Assert that the model's confidence threshold was set correctly.
        self.assertEqual(model.conf, 0.05)

    @patch("builtins.print")
    @patch("PIL.Image.open")
    @patch("inference.loadModel")
    def test_inference(self, mock_load_model, mock_image_open, mock_print):
        # Mock the model's output and behavior.
        mock_model = MagicMock()
        mock_results = MagicMock()
        mock_model.return_value = mock_results
        mock_load_model.return_value = mock_model

        # Mock image opening.
        mock_image_open.return_value = MagicMock()

        # Create a fake arguments object.
        args = MagicMock()
        args.images = ["image1.jpg", "image2.jpg"]
        args.output_dir = "./mock_output_dir"

        # Run inference.
        inference.inference(args)

        # Verify model was called on each image.
        mock_image_open.assert_any_call("image1.jpg")
        mock_image_open.assert_any_call("image2.jpg")

        # Check if results.save was called with the correct output directory.
        mock_results.save.assert_called_with(save_dir=args.output_dir)

        # Confirm print statements were made for completion.
        mock_print.assert_any_call("Inference complete for image1.jpg. Results saved to ./mock_output_dir")
        mock_print.assert_any_call("Inference complete for image2.jpg. Results saved to ./mock_output_dir")


if __name__ == '__main__':
    unittest.main()
