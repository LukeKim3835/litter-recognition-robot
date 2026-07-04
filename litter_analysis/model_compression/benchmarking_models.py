import os
from ultralytics import YOLO
import onnxruntime as ort
import cv2
import numpy as np
from PIL import Image
import time
import torch
from ultralytics.engine.results import Results
import json

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

base_model = YOLO("yolo_taco_model_original.pt")

base_model.to("cpu")

# Check if it's on CPU
print("Model device:", next(base_model.model.parameters()).device)

onnx_model = ort.InferenceSession("content/yolo_taco_model.onnx", providers=["CPUExecutionProvider"])

print("Execution Provider:", onnx_model.get_providers())

#onnx_model_quantized = ort.InferenceSession("content/yolo_taco_model_quantized.onnx")


def onnx_to_yolo_results(output, img_original):
    """Convert ONNX model output to Ultralytics YOLO Results object."""
    
    output = output[0]  # Remove batch dimension (Shape: 5, 8400)
    output = output.T  # Transpose to shape (8400, 5) -> Easier processing

    # Extract detection values
    boxes = []
    confidences = []

    for detection in output:
        x, y, w, h, conf = detection[:5]  # Extract bounding box + confidence
        print(f"x, y, w, h, conf = {detection[:5]}")

        if conf > 0.3:  # Confidence threshold
            x1 = int((x - w / 2) * img_original.shape[1] / 640)  # Rescale X
            y1 = int((y - h / 2) * img_original.shape[0] / 640)  # Rescale Y
            x2 = int((x + w / 2) * img_original.shape[1] / 640)
            y2 = int((y + h / 2) * img_original.shape[0] / 640)

            boxes.append([x1, y1, x2, y2, conf, 0])
            confidences.append(conf)

    # Convert detections to a `Results` object
    results = Results(
        orig_img=img_original,
        path=img_original,
        names={0: "litter"},  # Single-class detection
        boxes=torch.tensor(boxes, dtype=torch.float32),
        probs=torch.tensor(confidences, dtype=torch.float32),
    )
    return results


def onnx_preprocess(fp):
    img = cv2.imread(fp)
    img = cv2.resize(img, (640, 640))
    img = img.transpose(2, 0, 1)
    img = np.expand_dims(img, axis=0).astype(np.float32)
    return img

def base_preprocess(fp):
    img = Image.open(fp)


def onnx_postprocess(input_image, output, confidence_thres=0.85):
    # Transpose and squeeze the output to match the expected shape
    outputs = np.transpose(np.squeeze(output[0]))

    # Get the number of rows in the outputs array
    rows = outputs.shape[0]

    # Lists to store the bounding boxes, scores, and class IDs of the detections
    boxes = []
    scores = []
    class_ids = []

    # Calculate the scaling factors for the bounding box coordinates
    gain = 1#min(input_image.shape[0] / 640, input_image.shape[1] / 640)

    # Iterate over each row in the outputs array
    for i in range(rows):
        # Extract the class scores from the current row
        classes_scores = outputs[i][4:]
        print(classes_scores)

        # Find the maximum score among the class scores
        #max_score = np.amax(classes_scores)
        litter_score = classes_scores[0]

        # If the maximum score is above the confidence threshold
        if litter_score >= confidence_thres:
            # Get the class ID with the highest score
            class_id = np.argmax(classes_scores)

            # Extract the bounding box coordinates from the current row
            x, y, w, h = outputs[i][0], outputs[i][1], outputs[i][2], outputs[i][3]

            # Calculate the scaled coordinates of the bounding box
            left = int((x) / gain)
            top = int((y) / gain)
            width = int(w / gain)
            height = int(h / gain)

            # Add the class ID, score, and box coordinates to the respective lists
            class_ids.append(class_id)
            scores.append(litter_score)
            boxes.append([left, top, left+width, top+height])

    # Apply non-maximum suppression to filter out overlapping bounding boxes
    indices = cv2.dnn.NMSBoxes(boxes, scores, confidence_thres, 0.5)

    # Initialize an empty list to store the final results
    final_results = []

    # Iterate over the indices of the filtered detections
    for i in indices:
        box = boxes[i]
        score = scores[i]
        class_id = class_ids[i]

        final_results.append({
            "box": box,
            "score": score,
            "class_id": class_id
        })


    return final_results
    
def plot_results(original_img, results):
    # Load the original image for visualization
    if isinstance(original_img, str):
        img_for_display = cv2.imread(original_img)
    elif isinstance(original_img, np.ndarray) and original_img.ndim == 4:
        # If it's the preprocessed image (NCHW format), convert it back for display
        img_for_display = original_img[0].transpose(1, 2, 0).astype(np.uint8).copy()
    else:
        img_for_display = original_img.copy()
    
    for result in results:
        cv2.rectangle(img_for_display, (result["box"][0], result["box"][1]), 
                     (result["box"][2], result["box"][3]), (0, 0, 255), 2)
    cv2.imshow("Results", img_for_display)
    # Use a shorter timeout and check for specific key to exit
    key = cv2.waitKey(10000) & 0xFF
    if key == 27 or key == ord('q'):  # Exit on ESC or 'q' key
        cv2.destroyAllWindows()
        return
    cv2.destroyAllWindows()

fp = "22.jpg"

start = time.time()
results = base_model.predict(base_preprocess(fp), conf=0.75)
print(results)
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

# Plot the results on the original image
img = cv2.imread(fp)
for result in results:
    boxes = result.boxes
    for box, conf in zip(boxes.xyxy, boxes.conf):
        x1, y1, x2, y2 = box.tolist()
        # Draw rectangle
        cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
        # Add confidence text
        cv2.putText(img, f"{conf:.2f}", (int(x1), int(y1)-10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

cv2.imshow("Base Model Results", img)
key = cv2.waitKey(10000) & 0xFF
if key == 27 or key == ord('q'):  # Exit on ESC or 'q' key
    cv2.destroyAllWindows()


print(f"midpoints: {midpoints}")
end = time.time()  # End time

print(f"Time taken: {end - start:.6f} seconds")

start = time.time()
original_img = onnx_preprocess(fp)
res = onnx_model_outputs = onnx_model.run(None, {"images": original_img})
print([r.shape for r in res])
res = onnx_postprocess(original_img, res)

for result in res:
    print(result)

end = time.time()  # End time

# Pass the file path instead of the preprocessed image
plot_results(fp, res)
print(f"Time taken: {end - start:.6f} seconds")

start = time.time()
#onnx_model_quantized_outputs = onnx_model_quantized.run(None, {"images": onnx_preprocess(fp)})
end = time.time()  # End time

print(f"Time taken: {end - start:.6f} seconds")