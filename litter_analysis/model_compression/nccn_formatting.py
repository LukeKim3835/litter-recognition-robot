from ultralytics import YOLO

model = YOLO("models/yolo_taco_model.pt")

model.export(format="ncnn")

#ncnn_model = YOLO("models/yolo_taco_model_quantized.ncnn")

#ncnn_model.export(format="ncnn")