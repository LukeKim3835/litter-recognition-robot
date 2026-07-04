# Fifth Client Meeting - 24/01/2025: Biweekly Sprint Review

## Roundtable
The meeting started with a brief overview on who worked on what, and a big issue we faced being the cameras not working with the Raspberry Pi.
We then each discussed our parts in more detail, as follows:

**Finn**:
- Logging system that logs a variety of data, including: classifications, time-stamps of detections, confidence levels, inference durations, depth map durations, robotics durations (the latter three for analysis on bottlenecks of the system).
- Asynchronous controller to ensure the system runs quicker given the computational limitations of the Pi.
- Setting up Docker (the client was then asked about whether he would want us to release to him using Docker, and said possibly but for the Beta a demo would be fine - but Docker is necessary for the rollout).
It was then explained to the client that only the Dockerfile and compose files have been setup (and tested) and that we have yet to setup the use of a registry due to authentication issues with the organisation.
- Trying to get the cameras working on the Pi with Luke and Dev.

We then discussed when the Beta release is, and what we plan to do for it:
- Fix the cameras as it is a massive bottleneck on getting other work done (getting everything working together).
- Finish the logging system.
- Finish the classification model.


**Ben**:
- Training multiple different pre-trained image detection architectures that also do classification.
- Comparing the models to our critical requirements (which are: inference time on the Pi, accuracy, and recall and precision).
- Is planning to write up reports to compare the models so that we know which ones are best to use in different situations.
- Has created a mockup/wireframe for the UI (which was then shown to the client and the different sections were discussed). 

**Dev**:
- Writing up documentation for the stereo vision, including: how to use it, details about each key part + the process.
- Trying to get the cameras working on the Pi with Luke and Finn (and explained that it keeps throwing erros and we're not yet sure of the cause + that we're meeting up today to fix it).

**Luke**:
- Resolving ongoing issues with the Pi.
- Trying to get the cameras working on the Pi with Finn and Dev.
- Tested the classification model on the Pi with Finn to analyse its efficiency.


## Structure for the Beta

### Our intended structure
We began by explaining the different agile ceremnies we held to improve for the future, and that we would start doing these agile ceremonies in the future as well.

The first point to focus on for Finn, Luke, and Dev is getting the cameras working, and then everything else will follow from there.

Finn will be working on the logging system - adding calculations and statistics such as averages and totals.

Ben will be working on the classification model and the UI.

Dev and Luke will be working on the robotics, e.g. converting the 3D coordinates into commands for the robot arm.
If setting up the cameras begins to take too long, research and implementation for this will be started in parallel.

For the testing day, it's likely that not everything intended for the Beta will be completed (especially because we will have to write unit and integration tests for some parts), but we will try to finish as much as possible. 

### Client's Advice:
Priority is to put together a simple definition of what the Beta product is.
Then identify the core technical requirements of the definitions, ensuring we think about what the definition of done is for each of them.

We need to be very careful with allocation of team resources. Focus on the bits we actually need.

## Meeting Dates
We have moved the meeting that would have been on February 14th (Beta deadline) to the 10th at 2p.m.
This meeting will be a review and will allows us to decide on what is necessary before the deadline.

The next meeting is supposed to be on February 1st, however that is testing day and so we will need to reschedule.

For now, we need to come up with the technical pillars and definitions of done, so that we can have a serious conversation around what's feasible for the Beta.
