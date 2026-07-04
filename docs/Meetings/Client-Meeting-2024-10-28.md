# Third Client Meeting - 28/10/2024: Biweekly Sprint Review

## Deep Learning
The deep learning section of this project has been split up into building up and training an accurate model, and Inference (on both the Raspberry Pi and AWS).
### Finn
- Communicated with the other group and Sarah on the contract and what is feasible to achieve in this project.
- Research and analysis on whether it's best for us to perform inference on AWS or directly on the Raspberry Pi (the result was a hybrid approach, which research into was then conducted).
- Trained a Yolov5s (small) model on the TACO dataset and got the inference working. This feeds into using the inference to then setup and test AWS (and upload images from a laptop, which will later be replaced by the Raspberry Pi).
- Created more technical user stories to improve development.
- Updated the pull request template to be more personalised to our project.
- Added the license to the repo.
- Other general admin such as submitting the ethics form, adding epics to the Kanban Board, adding priority and feature labels.


### Ben
Ben worked on a more accurate Deep Convolutional Neural Network model to replace and outperform the baseline model trained by Finn.

The model (currently being trained - a GPU has been obtained to speed up training):
 - Uses an untrained baseline model (examples of these are YOLO and Faster R-CNN)
 - Classifies and localises (places a bounding box aorund) the litter in an image.
 - Is being trained primarily on the TACO dataset using Stochastic Gradient Descent but will in the future be finetuned with images we create (specifically based around the roadside as a lot of the images in the TACO dataset are not on the roadside).
 - Developed in Google Colab.


# Robotics
The robotics section of this project has so far been split up into extracting the depth of objects from the cameras, and control of the robotic arm with the Raspberry Pi and Arduino. Currently robotics is limited due to
the necessary hardware not arriving yet.
### Dev
Both Dev and Luke have been collaborating on sourcing hardware.
Dev has also worked on:
- Extracting the depth using Stero Vision from a dual-camera setup.
- Due to the cameras not having been sourced yet Dev has been using his own camera to test and has started by callibrating them in preparation for Stereo Vision.


### Luke
Both Luke and Dev have been collaborating on sourcing hardware.
Luke has also worked on:
- Researching hardware setups (e.g. looking into appropriate cameras to use for Stereo Vision).
- Getting in contact with Sarah and the Tech Hub to source the hardware.
- Currently working on skeleton code to use for processing on the Raspberry Pi and controlling the Arduino (which controls the robotic arm).
- To get communication between the Raspberry Pi and Arduino working Luke has used Serial Communication in Python.


## MVP
Our plan for the MVP will be to pull all of these parts together and get them working. AS such, the core part of the MVP will be obtaining the final deep learning model (although this may be finetuned in the future with more pictures
we source), extracting the depth information from the bounding box using Stereo Vision, and sending appropriate commands to the Raspberry Pi. 

## To-Do
- Final two week sprint leading up to the MVP:
  - Each team member needs to finish (or reach an acceptable stage with) their respective section of the project.
  - The team needs to collaborate and connect each section of the project together.
  - The project in its entirety needs to be tested (each individual section should have been tested throughout development).
- Send over an interim report next week to the client.
