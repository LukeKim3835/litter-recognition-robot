import os
import json
import shutil

dataset_dir = "archive/data"

images_dir = os.path.join(dataset_dir, "images")  # Path to images in TACO dataset
annotations_path = os.path.join(dataset_dir, "", "annotations.json")  # Path to annotations file
labels_dir = os.path.join(dataset_dir, "labels")
os.makedirs(labels_dir, exist_ok=True)
os.makedirs(images_dir, exist_ok=True)

# Load annotations
with open(annotations_path, "r") as f:
    annotations = json.load(f)




# Convert TACO annotations to YOLO format
def convert_to_yolo_format(annotation, image_width, image_height):
    """Convert TACO annotation to YOLO format."""
    x, y, width, height = annotation
    x_center = (x + width / 2) / image_width
    y_center = (y + height / 2) / image_height
    bbox_width = width / image_width
    bbox_height = height / image_height
    return x_center, y_center, bbox_width, bbox_height

# Move images from each batch to a single directory and create YOLO-formatted labels
for img_data in annotations["images"]:
    img_id = img_data["id"]
    img_filename = img_data["file_name"]
    batch_dir = os.path.join(dataset_dir, img_filename.split('/')[0])  # e.g., "batch_1"
    img_path = os.path.join(batch_dir, img_filename.split('/')[1])  # relative path to image file
    new_img_path = os.path.join(images_dir, f"{img_id}.jpg")  # new image path in unified dir

    # Move image to unified images directory
    print(img_path, new_img_path)
    shutil.move(img_path, new_img_path)

    # Prepare YOLO annotation
    img_width, img_height = img_data["width"], img_data["height"]
    label_path = os.path.join(labels_dir, f"{img_id}.txt")
    img_annotations = [ann for ann in annotations["annotations"] if ann["image_id"] == img_id]

    with open(label_path, "w") as f:
        for ann in img_annotations:
            category_id = 0  # Assign all litter to single category
            bbox_yolo = convert_to_yolo_format(ann["bbox"], img_width, img_height)
            f.write(f"{category_id} {' '.join(map(str, bbox_yolo))}\n")


