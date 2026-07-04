import argparse
import torch
from PIL import Image


def parseArguments():
    parser = argparse.ArgumentParser(description="Run YOLOv5 inference on input images.")
    parser.add_argument("images", nargs="+", help="Paths to image files for inference.")
    parser.add_argument("--output_dir", default="./runs/detect/exp", help="Directory to save results")
    args = parser.parse_args()
    return args

def loadModel():
    # Load custom YOLOv5 model
    model = torch.hub.load("ultralytics/yolov5", "custom", path="./runs/train/litter_detection1/weights/best.pt")
    # Adjust confidence and ensure all classes are considered
    model.conf = 0.05  # Lower confidence threshold
    return model

def inference(args):
    model = loadModel()
    for image_path in args.images:
        try:
            im = Image.open(image_path)
            results = model(im)
            results.save(save_dir=args.output_dir)
            print(f"Inference complete for {image_path}. Results saved to {args.output_dir}")
        except Exception as e:
            print(f"Error processing {image_path}: {e}")


if __name__ == "__main__":
    args = parseArguments()
    inference(args)
