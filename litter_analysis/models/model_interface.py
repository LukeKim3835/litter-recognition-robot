import torch
import json
from ultralytics import YOLO
from PIL import Image
import matplotlib
import matplotlib.pyplot as plt
import torchvision.transforms as T
import torchvision
import os
import traceback

os.environ["QT_QPA_PLATFORM"] = "xcb"
matplotlib.use('Agg')

class Predictor:
    def __init__(self, model_path):
        self.model_path = model_path


class YOLOPredictor(Predictor):
    def __init__(self, model_path):
        super().__init__(model_path)
        self.model = YOLO(model_path)
    
    def predict(self, image, conf_threshold=0.75):
        """
        Make predictions on an in-memory image using the YOLO model

        Args:
            image: PIL Image object or numpy array
            conf_threshold: Confidence threshold for predictions (default: 0.75)

        Returns:
            midpoints: List of midpoints for detected bounding boxes
        """
        # Get results from the model prediction
        results = self.model.predict(image, conf=conf_threshold)

        midpoints = []
        if results:
            # Access the bounding box predictions from the results object
            for result in results:
                xyxy = result.boxes.xyxy  # Bounding boxes' coordinates.
                conf = result.boxes.conf  # Confidence levels of the predictions.
                # Check if there are any boxes detected in this result.
                if len(xyxy) > 0:
                    # Loop through all of the coordinates and confidence levels.
                    for box, score in zip(xyxy, conf):
                        x1, y1, x2, y2 = box
                        # Calculate the midpoint of the bounding box.
                        x_mid = (x1 + x2) / 2
                        y_mid = (y1 + y2) / 2
                        midpoint = torch.tensor([x_mid, y_mid])
                        midpoints.append({"midpoint": midpoint, "conf": score.item()})

        return midpoints
    

class FasterRCNNPredictor(Predictor):
    def __init__(self, model_path):
        super().__init__(model_path)
        try:
            self.model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=False, num_classes=61)
            self.model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
            self.model.eval()
        except Exception as e:
            print(f"Warning: Could not load FasterRCNN model: {e}")
            # Initialize with empty model
            self.model = None

    def preprocess_image(self, image):
        # Pillow Image
        transform = T.Compose([
            T.ToTensor(),
        ])
        return transform(image).unsqueeze(0)

    
    def predict(self, image, conf_threshold=0.45):
        """
        Make predictions on an in-memory image using the YOLO model

        Args:
            image: PIL Image object or numpy array
            conf_threshold: Confidence threshold for predictions (default: 0.75)

        Returns:
            midpoints: List of midpoints for detected bounding boxes
        """
        if self.model is None:
            print("Warning: FasterRCNN model not loaded, returning empty results")
            return []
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
        def compute_iou(boxA, boxB):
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

        # Merge overlapping boxes
        merged_results = []
        for r in results:
            merged = False
            for mr in merged_results:
                if compute_iou(r['boxes'], mr['boxes']) > 0.5:
                    # Combine scores, keep box & label from the first
                    mr['conf'] += r['conf']
                    merged = True
                    break
            if not merged:
                merged_results.append(r)

        # Overwrite results with merged results
        results = merged_results
        
        print(", ".join([str(r['conf']) for r in results]))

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
    

def get_category_map():
    with open("categories.json", "r") as f:
        raw_data = f.read()
    cats = json.loads(raw_data)
    category_map = {}
    for cat in cats:
        category_map[cat["id"]] = cat["supercategory"]
    return category_map

    


if __name__ == "__main__":

    predictor = YOLOPredictor("yolo_taco_model.pt")
    fasterrcnn_predictor = FasterRCNNPredictor("fasterrcnn_resnet50_fpn.pt")

    image_dir = "../../data/images"
    image_files = [f for f in os.listdir(image_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]

    cat_map = get_category_map()
    print(cat_map)

    for image_file in image_files:
        try:
            print(image_file)
            image_path = os.path.join(image_dir, image_file)
            image = Image.open(image_path)

            # Run the model on the image
            midpoints = fasterrcnn_predictor.predict(image)

            # Plot the image and midpoints
            fig, ax = plt.subplots(1, 1, figsize=(12, 8))
            ax.imshow(image)  # Plot original image
            if midpoints:
                for midpoint in midpoints:
                    ax.plot(midpoint["midpoint"][0], midpoint["midpoint"][1], 'rx', markersize=10)  # Plot red x at midpoint
                    ax.annotate(cat_map[midpoint["class"].item()] + f", conf: {midpoint['conf']:.2f}", xy=(midpoint["midpoint"][0], midpoint["midpoint"][1]), xytext=(5,5), textcoords="offset points", ha='left', fontsize='20', color='blue')
                ax.set_title("Litter Detection")
                ax.axis("off")
                plt.savefig(f'out/{image_file}.png', dpi=300, bbox_inches='tight')  # Save as PNG with high resolution
        except:
            print(f"failed to process image {image_file}")
            print(traceback.format_exc())