## Introduction

This section of the project is concerned with detecting and classifying litter.
Many different model architectures and approaches are tried and compared to identify the approach best suited to our needs.

## Dataset

The most relevant dataset to our problem is the TACO dataset, which can be found [here](http://tacodataset.org/).
We use the TACO dataset to finetune image recognition models to achieve better performance on our task.

## Approach

The basic approach is to take many different small image models, which have already been trained for general purpose image detection and classification, and to finetune them on litter.
This utilises the concept of transfer learning, a machine learning technique where a model developed for a specific task is reused as the starting point for a model on a second, related task.

### Key Concepts of Transfer Learning
A model trained on a large dataset serves as the basis for transfer learning.
We then adapt this pre-trained model to a new specific task by training it further on new data.

#### Pre-trained model as a feature extractor
The pre-trained models layers are used a fixed feature extractor, meaning we rely on the models pre-existing ability to deduce some structure (features) from data.
We then introduce new layers that are trained for the new task.

#### Retraining vs Finetuning

Retraining is when weights from the entire model are retrained. This can be computational expensive and trickier to do well.
Finetuning is where only a subset of layers and/or new layers are trained.

## Results

TODO

## User guide
