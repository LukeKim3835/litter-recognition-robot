import os
from ultralytics import YOLO
from PIL import Image
import torch
import cv2
def base_preprocess(fp):
    img = Image.open(fp)
    return img

def base_postprocess(results):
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

def plot_results(original_img, results):
    img = cv2.imread(original_img)
    # Resize the image to a smaller size for display
    height, width = img.shape[:2]
    max_height, max_width = 800, 1000  # Set maximum dimensions
    
    # Calculate the scaling factor to fit within max dimensions
    scale = min(max_height / height, max_width / width)
    if scale < 1:  # Only resize if the image is larger than max dimensions
        new_width = int(width * scale)
        new_height = int(height * scale)
        img_display = cv2.resize(img, (new_width, new_height))
    else:
        img_display = img.copy()
    
    # Draw on the original image first
    for result in results:
        boxes = result.boxes
        for box, conf in zip(boxes.xyxy, boxes.conf):
            x1, y1, x2, y2 = box.tolist()
            # Draw rectangle
            cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            # Add confidence text
            cv2.putText(img, f"{conf:.2f}", (int(x1), int(y1)-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # If we resized, draw the annotations on the display image too
    if scale < 1:
        for result in results:
            boxes = result.boxes
            for box, conf in zip(boxes.xyxy, boxes.conf):
                x1, y1, x2, y2 = box.tolist()
                # Scale coordinates for the resized image
                x1, y1, x2, y2 = int(x1*scale), int(y1*scale), int(x2*scale), int(y2*scale)
                # Draw rectangle
                cv2.rectangle(img_display, (x1, y1), (x2, y2), (0, 255, 0), 2)
                # Add confidence text
                cv2.putText(img_display, f"{conf:.2f}", (x1, y1-10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # Display the resized image
    cv2.imshow("Base Model Results", img_display)
    key = cv2.waitKey(10000) & 0xFF
    if key == 27 or key == ord('q'):  # Exit on ESC or 'q' key
        cv2.destroyAllWindows()

base_model = YOLO("content/yolo_taco_model.pt")


for file in os.listdir("datasets/archive/data/images"):
    if file.endswith(".jpg"):
        print(file)
        fp = os.path.join("datasets/archive/data/images", file)
        results = base_model.predict(base_preprocess(fp), conf=0.75)
        print(results)
        midpoints = base_postprocess(results)
        plot_results(fp, results)
