# Fourth Client Meeting - 28/10/2024:

## Discussion:
The meeting began by discussing the client's other concurrent projects/startups as well as previous projects. 


## Recap:
A general recap of the project MVP was discussed given that the previous meeting was a while ago, including:
 - Deep learning detection model and accuracy.
 - Robotic arm picking up objects manually.
 - Controller module that lays a foundation for connecting everything together.


## What's Changed:
Details about the further improvements since the last meeting were discussed, noting that not much work had been achieved considering exams and the Christmas holiday - however work has started up again -, including:
 - Beginning to train the classification model, testing out a few different approaches.
 - Making the controller/main.py asynchronous to improve efficiency given that the Pi has little computational capabilities. 


## Plans for the future:
 - Start off by distributing any undistributed workload.
 - Get everything working together, including:
	- Testing inference and stereo vision speeds on the Raspberry Pi.
	- Testing stereo vision with the cameras.
	- Getting the stereo vision and inference working together (the foundation for which has already been made).
  - Robotics.
 - Finish robotics (e.g. need to convert 3D coordinates to commands).
 - Finish training classification system.
 - Logging system (classification, number of litter, confidence levels, etc.).
 - UI.
 - Additionally, need to setup things like Docker, and do any stretch goals if possible.

The client mentioned getting data on the local environment (e.g. location from GPS) would be very useful for local authorities to know where to put bins.
The interface was also discussed, however the fact that both the interface and a database would need an internet connection was mentioned as this would pose a problem.


## Meeting Dates
 - The next client meeting is on the 24th, and then back to the usual schedule (so the following meeting date would be the 30th, then biweekly from there).
 - The team will meet on the 15th and plan the sprint - then get over a copy of the plans to the client. 
