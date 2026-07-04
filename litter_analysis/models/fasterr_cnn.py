import torch
from torchvision.models.detection import fasterrcnn_resnet50_fpn
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.transforms import functional as F
from torch.utils.data import DataLoader
from torchvision.datasets import CocoDetection
import torchvision.transforms as T
import os
import requests
import zipfile
import json
import shutil

class TACO_Dataset(CocoDetection):
    def __init__(self, img_folder, ann_file, transforms=None):
        super().__init__(img_folder, ann_file, transforms)
        #self.transforms = transforms

    def __getitem__(self, idx):
        img, target = super().__getitem__(idx)
        # if self.transforms is not None:
        #    img = self.transforms(img)
        return img, target

def get_transform():
    return T.Compose([
        T.ToTensor(),
        T.RandomHorizontalFlip(0.5),
    ])

dataset_url = "https://zenodo.org/records/3587843/files/TACO.zip"
dataset_dir = "./"
taco_zip_path = "taco_data.zip"

if not os.path.exists(taco_zip_path):
    print("Downloading TACO dataset...")
    response = requests.get(dataset_url, stream=True)
    with open(taco_zip_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

with zipfile.ZipFile(taco_zip_path, 'r') as zip_ref:
    zip_ref.extractall(dataset_dir)

data_base_dir = os.path.join(dataset_dir, "TACO/data")

"""
Docs: https://pytorch.org/vision/main/models/generated/torchvision.models.detection.fasterrcnn_resnet50_fpn.html
Expected Input:
  - Boxes: (FloatTensor[N,4]): true boxes in [x1,y1.x2,y2], 0 <= x1< x2 <= W, analogous for Y,H.
  - Labels: (Int64Tensor[N]): class labels for each box.

Our current input:
  - Images in batch_n/imageN.jpg
  - Annotations in annotations.json

For data loading/preparation, we will piggyback off of CocoDetection (a torchvision.datasets obj),
which expects annotations.json to have top level keys:
  - images:
    - list of dicts with metadata for each image
  - annotations:
    - list of dicts with bboxes or segmentation annotations for images
  - categories:
    - list of dicts where each dict describes object categories

We must format our input by:
  - Getting all images in single folder.
"""

annotations_path = data_base_dir
annotations_fp = os.path.join(annotations_path, "annotations.json")

with open(annotations_fp, "r") as f:
  annotations = json.load(f)

new_image_dir = os.path.join(data_base_dir, "images")

os.makedirs(new_image_dir, exist_ok=True)

def transform_image_file_structure(annotations):
  """
  This func should:
    - extract images from batch directories into single image directory.
    - update annotations to point to new image location
  """
  for i, image_annotation in enumerate(annotations["images"]):
    original_image_fp = image_annotation["file_name"]
    original_image_n = original_image_fp.split("/")[1]
    batch_n = original_image_fp.split("_")[1].split("/")[0]
    new_file_name = os.path.join("images", f"b{batch_n}_i{original_image_n}")

    # move image from original_image_fp to new_file_name
    print(f"moved file from {original_image_fp}, to {new_file_name}")
    shutil.copy(os.path.join(data_base_dir, original_image_fp), os.path.join(data_base_dir, new_file_name))

    # update annotations["images"]["file_name"] to new_file_name
    annotations["images"][i]["file_name"] = new_file_name


    # write annotations.json over original annotations

print(annotations["images"][0])
print(annotations["annotations"][0])
print(annotations["categories"][0])

train_dataset = TACO_Dataset(annotations_path, annotations_fp, get_transform())

def collate_fn(batch):
    images = []
    targets = []
    for img, target in batch:
        images.append(img)

        # Ensure target contains 'labels' key
        new_target = {}
        boxes = [torch.tensor([box[0], box[1], box[0] + box[2], box[1] + box[3]]).to(device) for box in [obj['bbox'] for obj in target]]
        new_boxes = torch.stack(boxes)  # Stack them into a [N, 4] tensor
        new_target['boxes'] = new_boxes
        new_target['labels'] = torch.as_tensor([obj['category_id'] for obj in target], dtype=torch.int64)
        new_target['image_id'] = torch.tensor([target[0]['image_id']], dtype=torch.int64)
        new_target['area'] = torch.as_tensor([obj['area'] for obj in target], dtype=torch.float32)
        new_target['iscrowd'] = torch.as_tensor([obj['iscrowd'] for obj in target], dtype=torch.int64)

        targets.append(new_target)

    return images, targets

train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True, collate_fn=collate_fn)
model = fasterrcnn_resnet50_fpn(pretrained=True)
num_classes = len(train_dataset.coco.getCatIds()) + 1
in_features = model.roi_heads.box_predictor.cls_score.in_features
model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes)

device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')
model.to(device)

optimizer = torch.optim.SGD(model.parameters(), lr=0.005, momentum=0.9, weight_decay=0.0005)
lr_scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.1)


print("Begin training...")
"""model.eval()
images, targets = next(iter(train_loader))
images = [img.to(device) for img in images]
targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
loss_dict = model(images, targets)
print(loss_dict)"""

num_epochs = 1
for epoch in range(num_epochs):
  model.train()
  epoch_loss = 0
  for images, targets in train_loader:
    images = [img.to(device) for img in images]
    targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
    
    loss_dict = model(images, targets)
    losses = sum(loss for loss in loss_dict.values())
    epoch_loss += losses.item()

    optimizer.zero_grad()
    
    losses.backward()
    
    optimizer.step()

  lr_scheduler.step()

  print(f"Epoch {epoch+1}/{num_epochs}, Loss: {epoch_loss/len(train_loader)}")

torch.save(model.state_dict(), 'fasterrcnn_resnet50_fpn.pth')

