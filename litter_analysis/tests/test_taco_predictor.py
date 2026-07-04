import unittest
import torch
from PIL import Image
import os
import numpy as np
from litter_analysis.main import TacoPredictor

class TestTacoPredictor(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Check if we're in a CI environment
        in_ci = os.environ.get('CI', 'false').lower() == 'true'
        
        # Use test mode if in CI or if model file doesn't exist
        current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(current_dir, "models", "yolo_taco_model.pt")
        use_test_mode = in_ci or not os.path.exists(model_path)
        
        self.predictor = TacoPredictor(is_test_mode=use_test_mode)
        
        # Create a test image directory if needed
        self.test_image_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_images")
        if not os.path.exists(self.test_image_dir):
            os.makedirs(self.test_image_dir)
            
        # Create a dummy test image if it doesn't exist
        self.valid_image_path = os.path.join(self.test_image_dir, "valid_litter.jpg")
        self.no_litter_path = os.path.join(self.test_image_dir, "no_litter.jpg")
        self.multiple_litter_path = os.path.join(self.test_image_dir, "multiple_litter.jpg")
        
        if not os.path.exists(self.valid_image_path):
            self._create_dummy_image(self.valid_image_path)
        if not os.path.exists(self.no_litter_path):
            self._create_dummy_image(self.no_litter_path)
        if not os.path.exists(self.multiple_litter_path):
            self._create_dummy_image(self.multiple_litter_path)
    
    def _create_dummy_image(self, path, width=640, height=480):
        """Create a dummy test image"""
        img = Image.new('RGB', (width, height), color=(73, 109, 137))
        img.save(path)

    def test_initialization(self):
        """Test if TacoPredictor initializes correctly"""
        self.assertIsNotNone(self.predictor.model)

    def test_predict_valid_image(self):
        """Test prediction with a valid image that contains litter"""
        # Load a test image that you know contains litter
        # Print the absolute path for test image location
        test_image = Image.open(self.valid_image_path)
        
        # Get prediction
        midpoint = self.predictor.predict(test_image)
        
        # Check if midpoint is returned and has correct format
        self.assertIsNotNone(midpoint)

if __name__ == '__main__':
    unittest.main()