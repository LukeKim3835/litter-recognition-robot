import os
import json
from pathlib import Path
import shutil  # Import shutil for copying files from one location to another.

# Load annotations from a JSON file.
with open('./TACO/data/annotations.json') as f:
    data = json.load(f)

# Define output paths for images and labels.
train_image_dir = 'taco_dataset/images/train'
train_label_dir = 'taco_dataset/labels/train'

# Create output directories if they don't exist.
os.makedirs(train_image_dir, exist_ok=True)
os.makedirs(train_label_dir, exist_ok=True)

# Counter for new file names.
counter = 0

# Create a mapping for renamed images and their dimensions.
image_mapping = {}

# Loop through the images to rename and store dimensions.
for img in data['images']:
    # A prefix is added for TACO dataset specific data.
    old_filename = "./TACO/data/" + img['file_name']  # e.g. './TACO/data/batch_1/000006.jpg'.
    width = img['width']
    height = img['height']
    
    # Define new filename with appropriate formatting (e.g. 00000.jpg).
    new_filename = f"{counter:05d}.jpg"
    
    # Move the image and update the mapping.
    old_image_path = Path(old_filename)  # Assuming images are in a subdirectory.
    new_image_path = os.path.join(train_image_dir, new_filename)
    
    if old_image_path.exists():
        # Copy the image to the new directory.
        shutil.copy(old_image_path, new_image_path)
        # Add to the mapping.
        image_mapping[old_filename] = (new_filename, width, height)  # Store new name and dimensions
        counter += 1
    else:
        print(f"Image not found: {old_image_path}")

# Loop through annotations to create YOLO format labels.
for annotation in data['annotations']:
    image_id = annotation['image_id']
    old_filename = "./TACO/data/" + data['images'][image_id]['file_name']  # Get the corresponding old filename.
    
    # Ensure that the old filename is in the mapping.
    if old_filename in image_mapping:
        new_filename, width, height = image_mapping[old_filename]  # Get new name and dimensions.
        
        # Define the label path.
        label_path = os.path.join(train_label_dir, f"{new_filename.replace('.jpg', '.txt')}")

        # Write the annotations to the label file.
        with open(label_path, 'w') as label_file:
            # Convert each annotation to YOLO format.
            class_id = annotation['category_id']
            # Get the bounding box.
            bbox = annotation['bbox']  # [x_min, y_min, width, height]

            # Calculate YOLO format values.
            # x_min and y_min are the coordinates of th top-left corner.
            # Calculations must be normalised.
            x_center = (bbox[0] + bbox[2] / 2) / width # bbox x center relative to entire image width.
            y_center = (bbox[1] + bbox[3] / 2) / height # bbox y center relative to entire image height.
            w = bbox[2] / width # Normalised width.
            h = bbox[3] / height # Normalised height.
            
            label_file.write(f"{class_id} {x_center} {y_center} {w} {h}\n") # YOLO format.
    else:
        print(f"Mapping not found for image: {old_filename}")

print(f"Processed {counter} images and created labels.")
