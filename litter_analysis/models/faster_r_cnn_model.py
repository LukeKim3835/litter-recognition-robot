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


# Extends the CocoDetection dataset class, allowing us to use dataset loading tooling
class TACO_Dataset(CocoDetection):
    def __init__(self, img_folder, ann_file, transforms=None):
        super().__init__(img_folder, ann_file)
        self.transforms = transforms

    def __getitem__(self, idx):
        img, target = super().__getitem__(idx)
        if self.transforms is not None:
            img = self.transforms(img)
        return img, target
    

# Allows us to reuse images multiple times by transforming images
def get_transform():
    return T.Compose([
        T.ToTensor(),
        T.RandomHorizontalFlip(0.5),
    ])

# Load dataset
dataset_dir = "dataset/images"
annotations_fp = "dataset/annotations"

train_dataset = TACO_Dataset(dataset_dir, "path/to/train/annotations.json", get_transform())

train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True, collate_fn=lambda x: tuple(zip(*x)))


model = fasterrcnn_resnet50_fpn(pretrained=True)
num_classes = len(train_dataset.coco.getCatIds()) + 1  # TACO categories + background
in_features = model.roi_heads.box_predictor.cls_score.in_features
model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes)

# Train on GPU if available, else use cpu. Warning: very slow on CPU. For best results we used a Google colab notebook with a T4 instance
device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')
model.to(device)

optimizer = torch.optim.SGD(model.parameters(), lr=0.005, momentum=0.9, weight_decay=0.0005)
lr_scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.1)

# Training loop
num_epochs = 10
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
    print(f"Epoch {epoch+1}, Loss: {epoch_loss:.4f}")


# Save the trained model as model checkpoint file
model_save_path = "faster_r_cnn_taco_model.pt"
torch.save(model.state_dict(), model_save_path)
print(f"Model saved to {model_save_path}")