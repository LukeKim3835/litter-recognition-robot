# Testing Day Feedback - 31/01/31

## Overview
In total there were 15 responses to the questionnaire, averaging a response time of 5 minutes.

The first section focussed on the general public's opinions on robots operating in public spaces, particularly performing litter collection tasks. The second section asked the participants to act as though they were the operators, and asked questions both related to the User Interface and to general features.

Section 1 is spit into two types of questions, inspired by different existing and well known questionnaries - GAToRS (which asks positve questions) and NARS (which asks negative questions). A combination of Likert Scale and long answer questions were used.

The results for the questionnaire may be biased due to the demographic only containing Computer Science students, who are more likely to be interested in and advocate for robotics.

## Section 1

### GAToRS Inspired

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q1.png)

The results clearly show a positive response to robots working in and cleaning up public areas, as the vast majority of answers support robots, even suggesting that most respondents have faith/trust in them. However, on three questions 20% of participants disagreed with the statements, and said they would prefer humans over robots for litter collection tasks and that they do not trust robots.

### Which is more important

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q2.png)

The majority of participants (53%) stated that both were equally important, suggesting that the project should take both into consideration. It is difficult, however, with this project to account for both, as it will either remove people's jobs and reduce risk of injury or let people keep their jobs but not reduce risk (as they will still be out there). It is possible, however, the robot is only deployed to smart motorways as intended, and thus workers can collect litter on other types of road instead.

33% of people said reducing risk of injury is more important than preventing job loss, indicating that the robot's intention of stopping workers from being at risk on smart motorways is a good and respected course of action.

### NARS Inspired

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q3.png)

The distribution clearly shows a unanimous response that, respondents are unsure about robots operating in public. On some questions the responses show that particpicants are not uneasy about autonomous robots, yet some questions show a lot of concern about potential malfunctions, especially regarding idenitfying dangerous situations, as well as privacy. 

Some questions were more evenly split, further showing that whilst participants would like autonomous robots to handle collection tasks and reduce risk to humans, there is a lot of unease. Hence, a lot of care would need to be taken into ensuring the robot is very accurate and safe, and has failsafes (e.g. manual intervention) to ensure risk is reduced. Additionally, all images captured by the robot should not be stored, and the general public's privacy should be respected.

## Section 2

### User Interface

#### Q4

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q4.png)

The distribution shows that participants are generally positive about the current state of the user interface, but improvements could be made. Participants agree that a manual override is important, and also that the data should be displayed graphically for better visualisation.


#### Q5

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q5.png)

This was a long answer question, and as such only 8 participants responded to it. Their answers were: 
![Diagram](./Images/Q5-Answers.png)

Most of these answers unfortunately mistook the User Interface for the command line which was used as a demo for participants to try controlling the robot arm (IDs 2, 3, 4, 5, 6, and 8). This was likely because they may have answered the questionnaire before/without noticing the User Interface demo next to them.

This feedback does, however, still prove useful when considering the manual override feature. The feedback shows us that clear instructions on how to move the robot arm are needed (potentially with visualisations), a stream of input should be used rather than single key presses and then waiting for movement, and this feature should be integrated with the UI.


### Operational Requirements & Features

#### Q6

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q6.png)

The feedback for this is mostly clear, stating that the following features should definitely be implemented:
- The robot should have the ability to detect hazardous waste separately from normal litter.
- The robot should be able to notify operators when it encounters an issue.
- The robot should have an emergency stop function accessible at all times.
- The robot should be able to record the location of litter collected.

The final feature had 20% of people disagree that it should be implemented, 13.3% of people neither agreed nor disagreed, and 66.7% of people either agreed or strongly agreed:
- The robot should be able to reach over the barriers on smart motorways.

The likely reason for disagreement here is the potential risk of the robot reaching over the barriers. There may have been some misunderstanding about what the barriers on smart motorways actually are as well.

#### Q8

The below diagram shows the distribution of answers to this question.
![Diagram](./Images/Q7.png)

This was a long answer question, and as such only 5 participants responded to it. Their answers were: 
![Diagram](./Images/Q7-Answers.png)

There are two features that were mentioned here, a camera for the operator see through (this is already intended to be added), and continouous input rather than pressing a single key and having to press enter. The latter feature is reasonable and would provide smoother control over the robot.


#### Q8 & Q9


The below diagram shows the distribution of answers to this question. Only 2 participants said yes.
![Diagram](./Images/Q8.png)

This was a long answer question, and as such only 2 participants responded to it. Their answers were: 
![Diagram](./Images/Q9.png)

The first feature was likely suggested in error (as mentioned earlier due to not noticing the UI demo and thinking the command line demo was the UI).

The second feature has already been mentioned.