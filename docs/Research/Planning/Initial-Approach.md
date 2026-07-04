# Approach to Developing an Autonomous Roadside Litter Detection and Disposal System

## Table of Contents

- [Project Overview](#project-overview)
- [System Architecture](#system-architecture)
- [Technologies and Tools](#technologies-and-tools)
- [Detailed Implementation Plan](#detailed-implementation-plan)
- [Data Collection and Preparation](#data-collection-and-preparation)
- [Detection of Man-Made Items](#detection-of-man-made-items)
- [Differentiation of Sizes and Categories](#differentiation-of-sizes-and-categories)
- [Effective Collection Methods](#effective-collection-methods)
- [Autonomous Navigation](#autonomous-navigation)
- [Integration and Testing](#integration-and-testing)
- [References and Resources](#references-and-resources)
- [Project Timeline](#project-timeline)

## Document Introduction
This document outlines a potential approach to the development of an autonomous roadside litter detection and disposal system.
This is a provisional document that does not take into account various factors including:
 - Budget constraints.
 - Project scope reductions following our initial meeting with the client.
 
## Project Overview
The goal is to develop an autonomous system mounted on a small vehicle capable of:

1. Detecting man-made litter in roadside environments, including grasslands, shrubs, and trees.
2. Differentiating between different sizes and categories of litter.
3. Determining and executing effective collection methods based on the litter's size and category.
4. Place the collected litter into a container for storage.

## System Architecture
The system could comprise the following main components:

- Perception Module: For sensing and detecting litter.
- Classification Module: For categorizing and sizing detected litter.
- Planning Module: For navigation and deciding on collection methods.
- Actuation Module: For the physical collection of litter.
- Hardware Platform: A small autonomous vehicle equipped with necessary sensors and actuators.

## Technologies and Tools

All technologies and tools suggested here are subject to client and university constraints and approval.
I have provided examples of suggested tools, that may not be feasible due to budget constraints.


### Hardware
- Sensors (some of the following):
  - RGB Cameras
  - Depth Cameras
  - LiDAR
  - IMU and/or GPS modules
- Computing Unit:
  - The requirements for a computing unit depend on whether all processing should take place on device, or if some processing should be offloaded to a cloud service.
- Actuators:
  - Robotic arm with gripper
  - Suction mechanism for small litter
- Autonomous Vehicle Platform:
  - Small UGV (Unmanned Ground Vehicle)

### Software
- Programming Languages:
  - Python and/or C++
- Machine Learning Frameworks:
  - PyTorch
- Simulation Tools for testing prior to development of a robotic system.
- Computer Vision Libraries:
  - OpenCV
- SLAM (Simultaneous Localisation and Mapping) and Navigation Libraries

## Detailed Implementation Plan

### Data Collection and Preparation

**Objective:** Gather and prepare a dataset suitable for training detection and classification models.

**Actions:**

1. Utilize Existing Datasets:
 - [TACO](http://tacodataset.org/) (Trash Annotations in Context) dataset for litter images in various contexts.

2. Custom Data Collection:
 - Capture images from local roadside environments to cover specific conditions.
 - Use data augmentation techniques to increase dataset diversity.

3. Annotation:
 - Label images for object detection tasks.

## Detection of Man-Made Items

**Objective:** Develop a model to detect litter in real-time within roadside environments.

**Technologies**:

- Object Detection Models:
  - YOLOv5.
  - R-CNN.

**Actions**:

1. Model Selection:
   - Start with YOLOv5 for initial prototyping due to its ease of use and pre-trained weights.
2. Training:
   - Fine-tune the model using the prepared dataset.
   - Use transfer learning to leverage pre-trained models on large datasets.
3. Optimization for Edge Devices:
   - Compress model for inference on edge devices.
4. Testing:
   - Validate model performance using a pre-defined metric.

**References**:

- [YOLOv5](https://github.com/ultralytics/yolov5)

## Differentiation of Sizes and Categories

**Objective:** Classify detected litter into predefined categories and estimate their sizes.

**Technologies**:

- Classification Models:
  - ResNet-50 or EfficientNet.
- Size Estimation:
  - Utilize depth data if available from on-board devices.

**Actions**:

1. Category Definition:
  - Define categories such as plastic, metal, paper, glass, etc.
2. Model Training:
  - Train classification models on cropped images of detected litter.
  - Use datasets with labeled categories.
3. Integration with Detection:
  - Combine detection and classification into a two-stage pipeline or use multi-label detection models.
4. Size Measurement:
  - Calculate object size using depth data and camera calibration parameters.
5. Thresholding:
  - Set size thresholds to categorize litter into small, medium, or large, which will inform the collection method.

**References**:

- [Deep Residual Learning for Image Recognition](https://arxiv.org/abs/1512.03385)
- [EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks](https://arxiv.org/abs/1905.11946)

## Effective Collection Methods

**Objective:** Determine and execute the appropriate collection method based on litter characteristics.

**Technologies**:

- Control Systems:
  - ROS MoveIt! for robotic arm manipulation.
- Actuators:
  - Robotic arm for grasping.
  - Suction mechanism for small items.

**Actions**:

1. Method Selection Algorithm:
  - Develop a decision tree or rule-based system that selects collection method based on size and category.
2. Robotic Arm Control:
  - Implement pick-and-place routines using ROS MoveIt!.
  - Incorporate vision-guided grasping techniques.
3. Suction Mechanism Control:
  - Design control systems to activate suction when appropriate.
4. Mechanical Design:
  - Ensure end-effectors are suitable for various litter types.

**References**:
- [MoveIt! An Open Source Software for Motion Planning](https://ieeexplore.ieee.org/document/7989386)
- [Springer Handbook of Robotics](https://link.springer.com/book/10.1007/978-3-319-10583-3)

## Autonomous Navigation

**Objective:** Enable the vehicle to navigate autonomously in rough roadside environments.


**Technologies**:

- Navigation Algorithms:
  - RTAB-Map for RGB-D SLAM.
- Path Planning:
  - ROS Navigation Stack with global and local planners.
- Obstacle Avoidance:
  - Utilize sensor data from LiDAR and cameras, subject to availability and hardware choices.

**Actions**:

1. Environment Mapping:
  - Create 3D maps of the environment (RTAB-Map).
2. Localization:
  - Implement localization techniques by combing on-board sensing devices.
3. Path Planning:
  - Configure global planners (Dijkstra's algorithm) and local planners (Dynamic Window Approach).
4. Terrain Adaptation:
  - Integrate terrain analysis to adjust speed and path based on ground conditions.
5. Obstacle Detection and Avoidance:
  - Process LiDAR and camera data to detect obstacles and update paths accordingly.

**References**:

- [RTAB-Map as an Open-Source Lidar and Visual SLAM Library for Large-Scale and Long-Term Online Operation](https://ieeexplore.ieee.org/document/8658315)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262162462/probabilistic-robotics/)

## Integration and Testing

**Objective:** Integrate all modules and validate the system through simulation and field testing.

**Actions**:

1. Software Integration:
  - Enable communication between perception, planning, and actuation modules.
2. Simulation Testing:
  - Create simulated environments (Gazebo).
  - Test navigation, detection, and collection in a controlled virtual setting.
3. Field Testing:
  - Start with controlled outdoor environments.
  - Gradually move to actual roadside environments.
4. Performance Evaluation:
  - Define KPIs such as detection accuracy, collection success rate, navigation efficiency.
  - Iterate on design based on testing results.
5. Safety Measures:
  - Implement emergency stop functions.
  - Ensure compliance with safety standards.

**References**:

- [Design and Use Paradigms for Gazebo, An Open-Source Multi-Robot Simulator](https://ieeexplore.ieee.org/document/1363655)
- [Programming Robots with ROS: A Practical Introduction to the Robot Operating System](https://learning.oreilly.com/library/view/programming-robots-with/9781491934728/)

## References and Resources

**Datasets**:
- [TACO Dataset](https://tacodataset.org/)

**Books**:
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262162462/probabilistic-robotics/) by Sebastian Thrun, Wolfram Burgard, and Dieter Fox.
- [Deep Learning](https://www.deeplearningbook.org/) by Ian Goodfellow, Yoshua Bengio, and Aaron Courville.

**Related Open-Source Projects**:
- ROS Packages: Navigation Stack, MoveIt!, RTAB-Map.
- OpenCV for computer vision tasks.