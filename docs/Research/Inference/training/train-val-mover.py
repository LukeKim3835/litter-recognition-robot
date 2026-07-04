import os
import shutil
import random

# Paths.
images_train_dir = 'taco_dataset/images/train'
labels_train_dir = 'taco_dataset/labels/train'
images_val_dir = 'taco_dataset/images/val'
labels_val_dir = 'taco_dataset/labels/val'

# Create validation directories if they don't exist.
os.makedirs(images_val_dir, exist_ok=True)
os.makedirs(labels_val_dir, exist_ok=True)

# Get a list of all image files in the training directory.
image_files = [f for f in os.listdir(images_train_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]

# Shuffle the list to randomize selection.
random.shuffle(image_files)

# Specify the number of validation images (20% of total images).
num_val_images = int(len(image_files) * 0.2)

# Select images for validation.
val_images = image_files[:num_val_images]

# Move selected images and their corresponding labels to validation directories.
for image in val_images:
    # Move the image.
    shutil.move(os.path.join(images_train_dir, image), images_val_dir)
    
    # Determine corresponding label file.
    label_file = image.replace('.jpg', '.txt').replace('.jpeg', '.txt').replace('.png', '.txt')
    
    # Move the label file.
    if os.path.exists(os.path.join(labels_train_dir, label_file)):
        shutil.move(os.path.join(labels_train_dir, label_file), labels_val_dir)
    else:
        print(f"Label file not found for {image}, skipping.")

print(f"Moved {num_val_images} images and their labels to validation set.")

