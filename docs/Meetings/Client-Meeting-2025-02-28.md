# Fifth Client Meeting - 28/02/2025: Beta Feedback

## Presentation
The meeting started off with a summary of what our Beta consists of and how it fits into the general plan for this project.
### General Plan:
- Detecting man-made litter in roadside environments (smart motorways), including grasslands and shrubs.
- Differentiating between different categories of litter.
- Determining and executing effective collection methods based on the litter's size and category.

### Beta:
Quite similar to the MVP unfortunately due to large hardware issues (getting the cameras to work with the Raspberry Pi).
- Convolutional Neural Network trained on the TACO dataset, as well as some pictures sourced by Ben H, that takes in an image and detects and classifies all litter. 
- Stereo vision code that extracts the depth from the coordinates of the aforementioned centres using a depth map.
- Robotic arm that can be controlled manually (by an Arduino) from a Raspberry Pi, with smooth motion.
- Main script that connects all of these together by reading frames from the cameras, performing inference on them, extracting the depth, and calculating 3D coordinates to pass into the robotics, all asynchronously. Also code to scan (rotate) the robot arm, calculate the angle, move it back, then continue scanning (rotating).

Currently the stereo vision code needs testing (delayed by lack of hardware which has now been obtained), and the main script needs to be tested with the correct stereo vision code.
This Beta fits into the project as it provides litter detection and classification, a controllable robotic arm to collect the litter, and the functionality to connect these two together.

## Changes Since the MVP:
- A logging system to store various kinds of data as the robot operates.
- A User Interface to display the data logged.
- Smoother robot arm movement with full 360 degrees range of motion.
- Code that should work with a singular camera in case the dual cameras do not work (this setup with the single camera assumes a fixed distance, so would not work in practice but is useful as a proof of concept for when the depth can be extracted using stereo vision).

## General Feedback:
Overall the client (Ben S) was somewhat pleased with our Beta as the project is almost there, but bottlenecked by the hardware.
The client was displeased, however, because not as much progress as hoped/promised was made since the MVP, and some people were late or didn't show up the client meeting.


## Next Steps
- Get new cameras and get them working.
- Test all of the code together and get the whole system working.
- Write code for the dual camera system to send coordinates to the robot arm (Arduino).
- Get the UI connected with the project.