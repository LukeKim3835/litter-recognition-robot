# Sixth Client Meeting - 14/03/2025: Biweekly Sprint Review + Retrospective

## Deck/Presentation

The deck used for this meeting can be found [here](./Client-Meeting-2025-03-14-Deck.pdf).

### Roundtable

The deck covered what we had each achieved since the last meeting, how we resolved the problems we faced (namely switching out the Pi cameras for USB cameras). For details on this, see the link above. A summary of this is as follows:
- Dev discussed that the cameras were switched to USB as the Pi cameras seemed impossible to get working, and the quality of the USB cameras is greater so likely to improve results.
- Ben added changes to the UI (and demoed them), including:
  - User registration/authentication via a register/login page.
  - Started the ability to register your robot with your account, so that it can be controlled and monitored from the UI.
  - Performance dashboard to display the statistics.
  - New feature that allows you to upload images of litter and draw bounding boxes around them, so they can be used for training the model further (important as the TACO dataset is mostly images taken from a top-down view, whereas our setup is from a different angle).
- Luke designed a cat file for a camera mount to hold the cameras in place on the robot. It will be created by the University's 3D printer.
- Luke wrote code to extract key features and map them into the 3D space, so the robot can move to the 3D coordinates provided by the controller.
- Luke wrote code to implement the Inverse Kinematics algorithm, which controls the different joins of the robot arm to move the arm to the coordinates effectively. There is a ±2cm error, but based on several tests and the new cameras, the error will reduce and the auto-pickup system will become more accurate.
- Finn updated the controller to integrate with Luke's new robotics code.
- Finn wrote code to perform the scanning routine (check for litter, if detected then pick it up, place it in the container/bin, return back to the scanning position, then rotate by 10 degrees and repeat). This hasn't been tested yet as the cameras were only recently fixed, but theoretically should work fine and will be tested soon.
- Finn wrote handover documentation + analysis on the user feedback from the Testing Day.
- Ben has reduced the inference time from 600ms to 400ms, but intends to reduce the times even further. This was achieved by optimisation techniques such as quantisation, pruning, and accelerator platforms.

### Next Sprint

The deck also covered our next steps for the project, for which the client pointed out that we should focus on getting the whole system working end-to-end before working more on optimisations. The next steps are:
- Further updates to the User Interface.
- Finish up integration of each section of the project.
- Finalise the hardware setup with the robot arm, cameras, camera mount, Pi and Arduino.
- Tidy everything up such that a new owner/operator can come along and use everything out of the box. 


## Client Feedback

The client was very pleased with our progress, as many different sections of the project have been developed a great amount since. Additionally, the client was very happy with our presentation, that everybody showed up on time to the meeting, and in general about our workflow, and reiterated their satisfaction multiple times throughout the meeting.

The _**final release demo date**_ is two weeks from this meeting as usual (Friday 28th March).

The client will try to come in for the celebration event, but due to other commitments may be unable to.

The release should be done (alongside the live demo) via sending over the files directly rather than through Docker.
