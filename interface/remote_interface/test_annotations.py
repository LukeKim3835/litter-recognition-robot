import requests
import json

d = [{"id": 71, "image": "/annotation_images/000000_KdFR1E3.jpg", "annotation": {"x": 705, "y": 1206, "width": 165, "height": 249}}, {"id": 72, "image": "/annotation_images/000001_cDpBy0H.jpg", "annotation": {"x": 795, "y": 725, "width": 517, "height": 211}}, {"id": 73, "image": "/annotation_images/000003_D4srFHB.jpg", "annotation": {"x": 698, "y": 1062, "width": 247, "height": 288}}, {"id": 74, "image": "/annotation_images/000004_FK69HNY.jpg", "annotation": {"x": 637, "y": 42, "width": 119, "height": 119}}, {"id": 75, "image": "/annotation_images/000005_8ylLRxq.jpg", "annotation": {"x": 780, "y": 533, "width": 171, "height": 284}}, {"id": 76, "image": "/annotation_images/000006_2WygB02.jpg", "annotation": {"x": 483, "y": 111, "width": 561, "height": 1379}}, {"id": 77, "image": "/annotation_images/000007_aZS6hAz.jpg", "annotation": {"x": 705, "y": 165, "width": 334, "height": 581}}, {"id": 78, "image": "/annotation_images/000008_BPyNOtV.jpg", "annotation": {"x": 20, "y": 414, "width": 1405, "height": 1596}}, {"id": 79, "image": "/annotation_images/000010_G2FHOWy.jpg", "annotation": {"x": 596, "y": 963, "width": 581, "height": 436}}, {"id": 80, "image": "/annotation_images/000011_0Nje1ru.jpg", "annotation": {"x": 481, "y": 1125, "width": 321, "height": 182}}]
annotations = []

for i in d:
    r = requests.get("http://localhost:8000{}".format(i["image"]))
    # Save the image to the images directory
    image_filename = i["image"].split("/")[-1]
    image_path = f"images/{image_filename}"
    
    # Create and write to the file
    with open(image_path, "wb") as f:
        f.write(r.content)
    
    # Append the image path and annotation information to annotations
    annotations.append({
        "image_path": image_path,
        "annotation": i["annotation"]
    })

with open("annotations.json", "w") as f:
    json.dump(annotations, f)