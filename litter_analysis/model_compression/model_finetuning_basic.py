import os
from ultralytics import YOLO

dataset_dir = "archive/data"

yaml_path = os.path.join("datasets", dataset_dir, "taco.yaml")
with open(yaml_path, "w") as f:
    f.write(f"""
    path: {dataset_dir}
    train: images
    val: images
    nc: 1
    names: ['Litter']
    """)



model = YOLO("yolov8n.pt")  # Load a YOLOv8 nano model (small and fast)

# Finetune the model
model.train(data=yaml_path, epochs=100, imgsz=640)

model.save("content/yolo_taco_model.pt")
