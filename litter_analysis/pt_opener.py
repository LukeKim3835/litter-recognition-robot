from ultralytics import YOLO

# Load model using Ultralytics library
model = YOLO('yolo_taco_model.pt')

# Access labels
labels = model.names
print("Labels:", labels)