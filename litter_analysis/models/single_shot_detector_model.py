import torch
from torchvision.models.detection import fasterrcnn_resnet50_fpn
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.transforms import functional as F
from torch.utils.data import DataLoader
from torchvision.datasets import CocoDetection
import torchvision.transforms as T
import os
from torchvision.models.detection import ssd300_vgg16
from torchvision.models.detection.ssd import SSDClassificationHead


# Data preparation
def get_transform():
    return T.Compose([
        T.ToTensor(),
        T.RandomHorizontalFlip(0.5),
    ])

class TACO_Dataset(CocoDetection):
    def __init__(self, img_folder, ann_file, transforms=None):
        super().__init__(img_folder, ann_file)
        self.transforms = transforms

    def __getitem__(self, idx):
        img, target = super().__getitem__(idx)
        if self.transforms is not None:
            img = self.transforms(img)
        return img, target

# Load dataset
train_dataset = TACO_Dataset("path/to/train/images", "path/to/train/annotations.json", get_transform())
val_dataset = TACO_Dataset("path/to/val/images", "path/to/val/annotations.json", get_transform())

train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True, collate_fn=lambda x: tuple(zip(*x)))
val_loader = DataLoader(val_dataset, batch_size=4, shuffle=False, collate_fn=lambda x: tuple(zip(*x)))

device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')

# Load SSD model
model = ssd300_vgg16(pretrained=True)
num_classes = len(train_dataset.coco.getCatIds()) + 1
model.head.classification_head = SSDClassificationHead(in_channels=model.head.classification_head.num_features, num_classes=num_classes)

model.to(device)

# Training loop (same as Faster R-CNN)
optimizer = torch.optim.SGD(model.parameters(), lr=0.002, momentum=0.9, weight_decay=0.0005)
lr_scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.1)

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


# Save trained model
model_save_path = "single_shot_detector_model.pt"
torch.save(model.state_dict(), model_save_path)
print(f"Model saved to {model_save_path}")