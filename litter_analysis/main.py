import torch
from ultralytics import YOLO
from PIL import Image
import matplotlib.pyplot as plt
import os
import torchvision
import torchvision.transforms as T

try:
    from pynput import keyboard
except ImportError as e:
    print(f"Warning: pynput could not be imported with error: ({e}). This feature is unavailable in this environment.")
    keyboard = None




class FasterRCNNPredictor():
    def __init__(self, model_path="models/fasterrcnn_resnet50_fpn.pt"):
        self.model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=False, num_classes=61)
        self.model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
        self.model.eval()

    def preprocess_image(self, image):
        # Pillow Image
        transform = T.Compose([
            T.ToTensor(),
        ])
        return transform(image).unsqueeze(0)
    
    def compute_iou(self, boxA, boxB):
        xA1, yA1, xA2, yA2 = boxA
        xB1, yB1, xB2, yB2 = boxB
        inter_x1 = max(xA1, xB1)
        inter_y1 = max(yA1, yB1)
        inter_x2 = min(xA2, xB2)
        inter_y2 = min(yA2, yB2)
        inter_w = max(0, inter_x2 - inter_x1)
        inter_h = max(0, inter_y2 - inter_y1)
        inter_area = inter_w * inter_h
        areaA = (xA2 - xA1) * (yA2 - yA1)
        areaB = (xB2 - xB1) * (yB2 - yB1)
        union_area = areaA + areaB - inter_area
        if union_area <= 0:
            return 0.0
        return inter_area / union_area

    
    def predict(self, image, conf_threshold=0.45):
        """
        Make predictions on an in-memory image using the YOLO model

        Args:
            image: PIL Image object or numpy array
            conf_threshold: Confidence threshold for predictions (default: 0.75)

        Returns:
            midpoints: List of midpoints for detected bounding boxes
        """
        with torch.no_grad():
            results = self.model(self.preprocess_image(image))

        res = results[0]
        n_boxes = res["boxes"].size(0)
        results = []
        boxes = res["boxes"]
        labels = res["labels"]
        scores = res["scores"]
        for i in range(n_boxes):
            results.append({'boxes': boxes[i], 'labels': labels[i], 'conf': scores[i].item()})

        # Function to compute the Intersection over Union between two boxes


        # Merge overlapping boxes
        merged_results = []
        for r in results:
            merged = False
            for mr in merged_results:
                if self.compute_iou(r['boxes'], mr['boxes']) > 0.5:
                    # Combine scores, keep box & label from the first
                    mr['conf'] += r['conf']
                    merged = True
                    break
            if not merged:
                merged_results.append(r)

        # Overwrite results with merged results
        results = merged_results
        
        midpoints = []
        if results:
            # Access the bounding box predictions from the results object
            for result in results:
                xyxy = result["boxes"]  # Bounding boxes' coordinates.
                conf = result["conf"]  # Confidence levels of the predictions.
                if conf < conf_threshold:
                    continue    
                # Check if there are any boxes detected in this result.
                x1, y1, x2, y2 = xyxy.tolist()
                # Calculate the midpoint of the bounding box.
                x_mid = (x1 + x2) / 2
                y_mid = (y1 + y2) / 2
                midpoint = torch.tensor([x_mid, y_mid])
                midpoints.append({"midpoint": midpoint, "conf": conf, "class": result["labels"]})

        midpoints = sorted(midpoints, key=lambda x: x["conf"], reverse=True)
        
        return midpoints


class TacoPredictor:
    def __init__(self, model_path=None, is_test_mode=False):
        """
        Initialize the TacoPredictor with a YOLO model

        Args:
            model_path: Path to the YOLO model file (default: None, will use default path)
            is_test_mode: If True, will use a mock model for testing
        """
        if model_path is None:
            # Get the directory where the current file (main.py) is located
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Construct path to the model file
            model_path = os.path.join(current_dir, "models", "yolo_taco_model.pt")
        
        if not is_test_mode:
            self.model = YOLO(model_path, "detect")
        else:
            # Create a mock model for testing
            self.model = self._create_mock_model()
    
    def _create_mock_model(self):
        """Create a mock YOLO model for testing purposes"""
        from unittest.mock import MagicMock
        mock_model = MagicMock()
        
        # Mock the predict method to return a sample result
        def mock_predict(img, conf=0.25, iou=0.45, **kwargs):
            from ultralytics.engine.results import Results
            import numpy as np
            
            # Create a mock Results object
            mock_result = MagicMock(spec=Results)
            
            # Set up boxes property
            mock_boxes = MagicMock()
            mock_boxes.xyxy = np.array([[100, 100, 200, 200]])  # Sample box
            mock_boxes.conf = np.array([0.8])  # Sample confidence
            mock_boxes.cls = np.array([0])  # Sample class
            
            mock_result.boxes = mock_boxes
            return [mock_result]
            
        mock_model.predict = mock_predict
        return mock_model

    def predict(self, image, conf_threshold=0.75):
        """
        Make predictions on an in-memory image using the YOLO model

        Args:
            image: PIL Image object or numpy array
            conf_threshold: Confidence threshold for predictions (default: 0.75)

        Returns:
            midpoints: List of midpoints for detected bounding boxes
        """
        cats = ['Aluminium foil', 'Battery', 'Aluminium blister pack', 'Carded blister pack', 'Other plastic bottle', 'Clear plastic bottle', 'Glass bottle', 'Plastic bottle cap', 'Metal bottle cap', 'Broken glass', 'Food Can', 'Aerosol', 'Drink can', 'Toilet tube', 'Other carton', 'Egg carton', 'Drink carton', 'Corrugated carton', 'Meal carton', 'Pizza box', 'Paper cup', 'Disposable plastic cup', 'Foam cup', 'Glass cup', 'Other plastic cup', 'Food waste', 'Glass jar', 'Plastic lid', 'Metal lid', 'Other plastic', 'Magazine paper', 'Tissues', 'Wrapping paper', 'Normal paper', 'Paper bag', 'Plastified paper bag', 'Plastic film', 'Six pack rings', 'Garbage bag', 'Other plastic wrapper', 'Single-use carrier bag', 'Polypropylene bag', 'Crisp packet', 'Spread tub', 'Tupperware', 'Disposable food container', 'Foam food container', 'Other plastic container', 'Plastic glooves', 'Plastic utensils', 'Pop tab', 'Rope & strings', 'Scrap metal', 'Shoe', 'Squeezable tube', 'Plastic straw', 'Paper straw', 'Styrofoam piece', 'Unlabeled litter', 'Cigarette']
        # Get results from the model prediction
        results = self.model.predict(image, conf=conf_threshold)

        midpoints = []
        if results:
            # Access the bounding box predictions from the results object
            for result in results:
                print(result)
                xyxy = result.boxes.xyxy  # Bounding boxes' coordinates.
                conf = result.boxes.conf  # Confidence levels of the predictions.
                cls = result.boxes.cls
                # Check if there are any boxes detected in this result.
                if len(xyxy) > 0:
                    print(f"Detection at {xyxy}")
                    # Loop through all of the coordinates and confidence levels.
                    for box, score, cls in zip(xyxy, conf, cls):
                        x1, y1, x2, y2 = box
                        # Calculate the midpoint of the bounding box.
                        x_mid = (x1 + x2) / 2
                        y_mid = (y1 + y2) / 2
                        midpoint = torch.tensor([x_mid, y_mid])
                        midpoints.append({"midpoint": midpoint, "conf": score.item(), "image": image, "class": cats[int(cls.item())]})

        print(f"Detected {len(midpoints)} bounding boxs, at: {midpoints}.")
        return midpoints


def on_press(key):
    global stop_program
    try:
        if key.char == 'q':  # Check if 'q' key is pressed.
            stop_program = True
            return False  # Stop the listener.
    except AttributeError:
        pass

if __name__ == "__main__":
    # Flag to stop the loop when 'q' is pressed.
    stop_program = False
    if keyboard:
        # Start listening for key press events in the background.
        listener = keyboard.Listener(on_press=on_press)
        listener.start()
    # Initialize the predictor
    predictor = TacoPredictor()

    # Get list of images from directory
    image_dir = "../data/images"
    image_files = [f for f in os.listdir(image_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]

    for image_file in image_files:
        if stop_program:
            print("Program stopped.")
            break
        else:
            print(image_file)
            image_path = os.path.join(image_dir, image_file)
            image = Image.open(image_path)

            # Run the model on the image
            midpoints = predictor.predict(image, conf_threshold=0.5)
            print(midpoints)

            # Plot the image and midpoints
            fig, ax = plt.subplots(1, 1, figsize=(12, 8))
            ax.imshow(image)  # Plot original image
            if midpoints is not None:
                for midpoint in midpoints:
                    ax.plot(midpoint["midpoint"][0], midpoint["midpoint"][1], 'rx', markersize=10)  # Plot red x at midpoint
            ax.set_title("Litter Detection")
            ax.axis("off")
            plt.show()

