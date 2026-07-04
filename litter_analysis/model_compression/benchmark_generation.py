from ultralytics import YOLO
from PIL import Image
import requests
import time
import pandas as pd
from io import BytesIO

def load_jpg_url(url):
    response = requests.get(url)
    response.raise_for_status()
    img = Image.open(BytesIO(response.content))
    return img

base_model = YOLO("models/yolo_taco_model.pt", task='detect')
onnx_model = YOLO("models/yolo_taco_model.onnx", task='detect')

with open("all_image_urls.csv", "r") as f:
    all_image_urls = f.read()

urls = all_image_urls.split(",")[:100]
imgs = [load_jpg_url(url) for url in urls]
print(urls[0])

# Base model prediction time
start = time.time()
for img in imgs:
    base_model.predict(img)
end = time.time()
total_seconds = end-start
avg_seconds = (end-start)/100
print(f"total_time: {total_seconds:.6f} seconds, avg: {avg_seconds:.6f}seconds")
base_model_stats = {"model": "Base Model","total_seconds": total_seconds, "avg_seconds": avg_seconds}

# Onnx model prediction time
start = time.time()
for img in imgs:
    onnx_model.predict(img)
end = time.time()
total_seconds = end-start
avg_seconds = (end-start)/100
print(f"total_time: {total_seconds:.6f} seconds, avg: {avg_seconds:.6f}seconds")
onnx_model_stats = {"model": "Onnx Model","total_seconds": total_seconds, "avg_seconds": avg_seconds}

df = pd.DataFrame([base_model_stats, onnx_model_stats])
print(df)
df.to_csv("benchmarking_stats.csv")        