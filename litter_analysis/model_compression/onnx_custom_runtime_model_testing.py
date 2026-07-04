import os
from ultralytics import YOLO
from PIL import Image
import torch
import cv2
import onnxruntime as ort
import numpy as np


def onnx_preprocess(fp):
    img = cv2.imread(fp)
    img = cv2.resize(img, (640, 640))
    img = img.transpose(2, 0, 1)
    img = np.expand_dims(img, axis=0).astype(np.float32)
    return img

def onnx_postprocess(input_image, output, confidence_thres=0.85):
    # Transpose and squeeze the output to match the expected shape
    outputs = np.transpose(np.squeeze(output[0]))

    # Get the number of rows in the outputs array
    rows = outputs.shape[0]

    # Lists to store the bounding boxes, scores, and class IDs of the detections
    boxes = []
    scores = []
    class_ids = []

    print(f"input_image.shape: {input_image.shape}")

    # Calculate the scaling factors for the bounding box coordinates
    gain = min(input_image.shape[2] / 640, input_image.shape[3] / 640)
    input(f"gain: {gain}")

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


def onnx_postprocess_2(input_image, output, confidence_thres=0.85):
    # open original image so we can draw on it
    input_image = Image.open(input_image).convert('RGB')
    from PIL import ImageDraw
    input_image_draw = ImageDraw.Draw(input_image)

    scaled_nms_output = output[0]
    for result in scaled_nms_output:
        # split the 4 box coords, 1 score, 1 class (ignored), keypoints
        (box, score, _, keypoints) = np.split(result, (4, 5, 6))

        # convert box from centered XYWH to co-ords and draw rectangle
        # NOTE: The pytorch model seems to output XYXY co-ords. Not sure why that's different.
        half_w = (box[2] / 2)
        half_h = (box[3] / 2)
        x0 = box[0] - half_w
        y0 = box[1] - half_h
        x1 = box[0] + half_w
        y1 = box[1] + half_h
        input_image_draw.rectangle(((x0, y0), (x1, y1)), outline='red', width=4)

    print("Displaying original image with bounding boxes.")
    input_image.show()


def plot_results(original_img, results):
    print(results)
    # Load the original image for visualization
    if isinstance(original_img, str):
        img_for_display = cv2.imread(original_img)
    elif isinstance(original_img, np.ndarray) and original_img.ndim == 4:
        # If it's the preprocessed image (NCHW format), convert it back for display
        img_for_display = original_img[0].transpose(1, 2, 0).astype(np.uint8).copy()
    else:
        img_for_display = original_img.copy()
    
    # Resize the image to a smaller size for display
    height, width = img_for_display.shape[:2]
    max_height, max_width = 800, 1000  # Set maximum dimensions
    
    # Calculate the scaling factor to fit within max dimensions
    scale = min(max_height / height, max_width / width)
    if scale < 1:  # Only resize if the image is larger than max dimensions
        new_width = int(width * scale)
        new_height = int(height * scale)
        display_img = cv2.resize(img_for_display, (new_width, new_height))
    else:
        display_img = img_for_display.copy()
    
    # Draw bounding boxes on the original image
    for result in results:
        cv2.rectangle(img_for_display, (result["box"][0], result["box"][1]), 
                     (result["box"][2], result["box"][3]), (0, 0, 255), 2)
    
    # Draw bounding boxes on the display image with scaled coordinates
    if scale < 1:
        for result in results:
            x1, y1 = int(result["box"][0] * scale), int(result["box"][1] * scale)
            x2, y2 = int(result["box"][2] * scale), int(result["box"][3] * scale)
            cv2.rectangle(display_img, (x1, y1), (x2, y2), (0, 0, 255), 2)
    
    # Display the resized image
    cv2.imshow("Results", display_img)
    # Use a shorter timeout and check for specific key to exit
    key = cv2.waitKey(10000) & 0xFF
    if key == 27 or key == ord('q'):  # Exit on ESC or 'q' key
        cv2.destroyAllWindows()
        return
    cv2.destroyAllWindows()



onnx_model = ort.InferenceSession("content/yolo_taco_model.with_pre_post_processing.onnx", providers=["CPUExecutionProvider"])
print("Execution Provider:", onnx_model.get_providers())


for file in os.listdir("datasets/archive/data/images"):
    if file.endswith(".jpg"):
        print(file)
        fp = os.path.join("datasets/archive/data/images", file)
        onnx_image = onnx_preprocess(fp)
        results = onnx_model.run(None, {"images": onnx_image})
        print(results)
        #midpoints = onnx_postprocess(onnx_image, results)
        #plot_results(fp, midpoints) 
        onnx_postprocess_2(fp, results)