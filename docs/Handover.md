# 2024-LitterRecognition2
## Table of Contents
- [Litter Recogition](#2024-litterrecognition2)
  - [Introduction](#introduction)
  - [Build and Execution](#build-and-execution)
  - [System Architecture](#system-architecture)
  - [Docker](#docker)
  - [Further Documentation](#further-documentation)

## Introduction

This project is a system to autonomously detect and dispose of roadside litter, which
often collects in the rough grassland, shrubs and trees next to the road, on smart motorways. It is a proof of concept, and as such uses a singular robot arm as well as a deep learning model to collect litter, where the arm is fixed to a table. It has been designed with the fact that movement will be incorproated in the future.

A more detailed project overview can be seen [here](../README.md#project-overview).

## Build and Execution

### Quick Links

- [Prerequisites](#prerequisites)
- [Environment Variables Setup](#environment-variables-setup)
- [Running the Project (Controller)](#running-the-project)
- [UI](#ui)

### Prerequisites

- Either clone the repository using: `git clone git@github.com:spe-uob/2024-LitterRecognition2.git` via SSH, or use Docker as outlined [here](#docker).
- Must have all dependencies defined in the `requirements.txt` found [here](../requirements.txt). The dependencies can be downloaded using the following: `pip install -r requirements.txt`

> [!Warning]
> Note that it specifies the following:
>
> `torch==2.6.0+cpu
> --extra-index-url https://download.pytorch.org/whl/cpu`
>
> This means only the CPU packages from PyTorch will be installed (this has been done to reduce memory usage, as torch is ~7GB). Similarly, the following has been specified:
>
> `opencv-python-headless` which means that OpenCV will run without a UI.
> If either are needed, the correct packages will need to be installed.

### Environment Variables Setup

There are no environment variables needed for this project, however to use the Docker workflow outlined [here](/.github/workflows/docker-publish.yml), GitHub secrets will need to be defined with the AWS username and password. 

### Running the Project

The controller is found [here](../controller/), and acts as the main entry point the entire system. There are two controllers present - `main.py` and `main_fixed.py`. The latter was intended for a singular camera, but unfortunately has not been tested as we switched focus onto the dual camera setup to work with the Stereo Vision code. The former is the main entry point and should be used when running the system.

To run it, either use [Docker](#docker) (recommended) or run the following in the terminal: `python main.py` or `python3 main.py` depending on your environment.

### UI

TBD.

## System Architecture

![Alt text](https://github.com/spe-uob/2024-LitterRecognition2/blob/dev/docs/Diagrams/Architecture%20Diagram.drawio.png)

> [!Note]
> The above architecture diagram shows AWS being used for inference. This was dropped, because the reduced inference time (achieved by AWS's powerful GPUs) is not worth the latency that comes with sending and receiving images from AWS.

### Project Structure

The project is organized into several directories to manage different aspects of the system, including the main entry point, litter detection (analysis), robotics, stereo vision, and tests.

```plaintext
Top-Level/
├── controller/        # Directory for the main control point of the project
│   ├── __init__.py    # Empty file that makes this directory a package
│   └── main.py        # Main entry point to connect the robot and detection system
│   └── ...            # Other files
|
├── litter_analysis/   # Directory for detection and classification-related files
│   ├── __init__.py    # Empty file that makes this directory a package
│   └── ...            # Other files
|
├── robotics/          # Directory for robotics-related files
│   ├── __init__.py    # Empty file that makes this directory a package
│   └── ...            # Other files
|
├── stereo_vision/     # Directory for stereo vision-related files
│   ├── __init__.py    # Empty file that makes this directory a package
│   └── ...            # Other files
|
├── data/              # Directory for data-related files
│   └── ...            # Files
|
└── tests/             # Directory for unit and integration tests
    ├── __init__.py    # Empty file that makes this directory a package
    └── ...            # Other files
```

### Links to Key Project Structure Sections

- [Main Entry Point - controller/](/controller/)
- [Litter Analysis - litter_analysis/](/litter_analysis/)
- [Robotics - robotics/](/robotics/)
- [Stereo Vision - stereo_vision/](/stereo_vision/)
- [Data - data/](/data/)
- [Tests - tests/](/tests/)


### GitHub Folder

**Structure**:

```plaintext
.github/
├── workflows/                  # Directory for the different workflows
│   ├── docker-publish.yml      # AWS ECR workflow
│   └── python-app.yml          # Python workflow
|
├── ISSUE_TEMPLATE/             # Directory for issue templates
│   └── ...
|
├── dependabot.yml              # Dependabot configuration
|
└── pull_request_template.md    # Pull request template
```

**Links to Sections**:

- [Workflows](/.github/workflows/)
- [Issue Templates](/.github/ISSUE_TEMPLATE/)
- [Dependabot Configuration](/.github/dependabot.yml)
- [Pull Request Template](/.github/pull_request_template.md)


### Miscellaneous Files

All of the docker related files can be found at the root level, namely:
- [Dockerfile](/Dockerfile)
- [docker-compose.dev.yml](/docker-compose.dev.yml): Use this for development.
- [docker-compose.prod.yml](/docker-compose.prod.yml): Use this for production.

The development compose file has the camera device commented out to make it easier to develop anything that does not require the cameras, however it can be commented out if needed. The production file excludes any bind mounts and importantly includes the camera device.

The initial project brief can be found [here](/docs/Litter-Recognition-Project-Proposal.pdf)


### License
The License can be found [here](/LICENSE)

This project uses the GNU AFFERO GENERAL PUBLIC LICENSE, because it makes use of YOLO models which require this project to use the aforementioned license. Please read through and make sure you understand it.


## Docker

The latest images can be pulled from AWS Elastic Container Registry (ECR) following these steps:
1. Configure your AWS login with the secret access key by executing the following in the terminal: `aws configure`. Then enter the details of the access key (the region name and output format should be left as default).
2. Login to AWS from the terminal by running: `aws ecr get-login-password --region eu-north-1 | docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com` ensuring you replace ACCOUNT_ID with our AWS account ID. You should see the message `Login Succeeded`.
3. Pull the image by running the following in the terminal: `docker pull ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com/litter-picking-system:latest` ensuring the correct tag is used (e.g. if you want the Beta release use `:v1.0.0-beta` instead of `latest`).

Once you have the image, a container can be built and run following these steps:
1. Ensure you have the cameras and Arduino setup and connected to the Raspberry Pi.
2. To build and run the container, execute the following in the terminal: `docker run -it ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com/litter-picking-system:latest` as before ensuring you replace `latest` with the correct tag if needed. The `-it` flag runs the container in interactive mode for debugging. See the list of possible flags here: https://docs.docker.com/reference/cli/docker/container/run/
3. If you need access to the container's files, run the following in the terminal: `docker run -it --entrypoint /bin/bash ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com/litter-picking-system:latest` and type `exit` once done.

Alternatively, if you have a compose.yml file, run the following in the terminal to build and run a container from the image: `docker-compose -f docker-compose.prod.yml up --build` replacing `docker-compose.prod.yml` with the name of the yml file.


## Further Documentation

Documentation for the individual sections of this project can be found at the following:
- [Controller](/controller/README.md)
- [Litter Analysis (Deep Learning)](/litter_analysis/README.md)
- [Robotics](/robotics/README.md)
- [Stereo Vision](/stereo_vision/README.md)

Some further documentation about the frameworks and technologies involved can be found at the following:
- [Docker](https://docs.docker.com/)
- [AWS](https://docs.aws.amazon.com/)
- [PyTorch](https://pytorch.org/docs/stable/index.html)
- [Ultralytics YOLO](https://docs.ultralytics.com/)
- [OpenCV](https://docs.opencv.org/4.x/index.html)
- [Arduino](https://docs.arduino.cc/)
- [Raspberry Pi](https://www.raspberrypi.com/documentation/)
