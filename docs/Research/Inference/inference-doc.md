# Documentation for the initial inference code

## Training

To first test inference on AWS, inference code needs to be written that works locally. To do this, a trained model is required. 

A small lightweight model (YOLOv5s) was trained on the TACO dataset using the YOLOv5 repo.

The YAML file I created for this is found in the training directory and contains a list of (currently) 60 labels that images can be classified with. These were generated from the annotations.json file in the TACO dataset and converted to be in the YOLO format by the *annotations-converter.py* script.

The *train-val-mover.py* script moves (at random) 20% of the training images to the validation folder, so that these can be used for validation when training the YOLO model. The remainder of the images are used for the training itself.

The *best.pt* and *last.pt* files can be found in *runs/train/litter_detection1/weights*, where *best.pt* is the best collection of weights throughout the 50 epochs that were ran, and *last.pt* is the final collection of weights that can be used to continue training if required.

## Inference

Inference is a short process on its own, and as such only requires a singular script *inference.py*. This loads the YOLOv5s model, and then loads the *best.pt* weights into it. It performs inference on images (paths to these images are passed in as commandline argyments) using these weights, and saves them to *runs/detect/exp* with each run incrementing the *exp* folder (exp stands for experiment).
