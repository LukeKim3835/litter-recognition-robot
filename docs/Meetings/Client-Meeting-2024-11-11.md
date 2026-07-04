# Fourth Client Meeting - 28/10/2024: MVP Feedback

## Presentation
The meeting started off with a summary of what our MVP consists and how it fits into the general plan for this project.
### General Plan:
- Detecting man-made litter in roadside environments (smart motorways), including grasslands and shrubs.
- Differentiating between different categories of litter.
- Determining and executing effective collection methods based on the litter's size and category.

### MVP:
- Convolutional Neural Network trained on the TACO dataset, as well as some pictures sourced by Ben H, that takes in an image and produces red X's on the centres of the bounding boxes (boxes drawn around the boundaries of the litter). 
- Stereo vision code that extracts the depth from the coordinates of the aforementioned centres using a depth map.
- Robotic arm that can be controlled manually (by an Arduino) from a Raspberry Pi.
- Main script that connects all of these together by reading frames from the cameras, performing inference on them, extracting the depth, and calculating 3D coordinates to pass into the robotics.

Currently the stereo vision code needs testing (delayed by lack of hardware which has now been obtained), and the main script needs to be tested with the correct stereo vision code.
This MVP fits into the project as it provides litter detection, a controllable robotic arm to collect the litter, and the beginning of the functionality to connect these two together.

Whilst each team member was going through their sections of the project in detail, the deep learning model was demoed by running through a selecion of images and the red X's displaying on the centres of the litter, and the robotic arm was demoed via a video of it being controlled.

## General Feedback
Overall the client (Ben S) was pleased with our MVP as it forms a good start towards the final plan.

Currently the MVP has only been tested on still images, so video feeds need to be implemented. Additionally, classification is an important requirement (the plan is to develop this for the Beta).
 
## Questions
Q: *Does the detection accuracy and speed of the model meet your expectations for this type of environment?*

A: The accuracy is good enough but would be better if it was above 90% (it's currently 89%), the speed is acceptable. Additionally, the model does not detect all of the litter if there is a lot in an image, so this could be improved.

Q: Are there any specific types of litter you’re most concerned about detecting?

A: The main litter types to look out for are the ones that produce the most pollution, namely: Disposable Electronics, Plastic Bottles, and Metal Cans (due to them being long lasting). Cardboard can be ignored for this project, and a stretch goal would be Cigarette Butts (highly polluting but difficult to detect and pickup).

Q: *Is there any additional data you’d like to see displayed in real-time during operation (e.g., litter count, types collected, error rates, etc.)?*

A: The classification is the priority, the litter count would also be very useful, as well as the confidence level of each object detected/classified.

Q: *Other than classification, are there any changes you would like to be made to the model?*

A: Currently the model has been trained on roadside environments, however the actual environment (smart motorways) will be much more grassy - the model should be finetuned to account for this. 

Q: *Our current stretch goal ideas are a UI and location saving, are there any others you can think of?*

A: Different manipulation strategies to pickup the litter based off of the classifications. Dynamic moving video (some mechanism to show the robot moving, a wheelbarrow was the given example).

Q: *How important is the UI to you?*

A: UI is not vital but would be good to have and make usage easier - it should include the classification, litter count, etc. as mentioned above. The UI should automate the start and end processes.


## Next Steps
- Develop classification model.
- Finish the main script and stereo vision so the nearest bounding box is selected.
- Extract and send commands to the robotic arm based off of the coordinates.
- Finetune the model to work better with litter in grass.
- Finetune the model to work better when there is a lot of litter.
- Create a UI and implement other stretch goals.
