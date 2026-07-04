# Controller Documentation

## Overview
The controller module is designed to act as the main point of access to the system, with the purpose of connecting
the different parts of this project together: the deep learning model, the stereo vision, and the robotics. This is
all done asynchronously, as the computational abilities of the Raspberry Pi are a big consideration and limitation.
Additionally, the controller module is where the data logging takes place (see below).


## User Instructions
### Running the system
To run the system, execute the below in a terminal (after installing the dependencies laid out in `requirements.txt`): 

`python3 main.py`

For the above to run, the dual camera module needs to be connected, and the robotic arm needs to be setup.
If a module not found error is encountered, ensure you have run the code from the correct location (from within the controller).

To stop the system from running, simply interrupt it using the keyboard: `CTRL C`.

### Arguments
`--output_dir`: The output directory the results of the inference to.

`--recalibrate`: If set then the cameras will be recalibrated as the system is setting up.

`--show-calibration-score`: A toggle for displaying te calibration score (a measure of how well a stereo camera system estimates depth).

`--visualise-maps`: A toggle for the visualisation of stereo vision maps.

## Developer Instructions

### Frame Processing
The controller contains the main loop for frame processing, and calls various methods from the stereo vision package to do so - this includes actually retreiving the frames as well as setting up the cameras.

The inference and depth map calculations are asynchronous as these are independent of each other, and a condition variable is used to start the robotics once *both* the bounding boxes and the depth map have been calculated. It is imperative a Mutex Lock is maintained to prevent data races, especially regarding the buffer storing the bounding boxes.


### Bounding boxes
The bounding boxes (_bboxes_) are defined to be dictionaries containing a midpoint, and either a confidence level or a depth. Which is used depends on the metric for deciding which piece of litter should be collected next - currently the closest piece of litter is selected, but we have set up the ability to do so with the largest confidence level as well.


### Logging
The data that gets logged is as follows:
- Classification.
- Confidence levels.
- Litter count.
- Processing times (depth maps, inference, and robotics).
- Timestamps (of litter collection).