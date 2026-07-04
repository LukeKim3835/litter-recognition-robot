# Agile Ceremonies - 16/01/2025

## Sprint Review (MVP) / Sprint Planning (2 weeks leading up to testing day - 01/02/2025):
The sprint review started off by clarifying what the MVP consists of and then discussing what was done since the last meeting:
- Finn: made the controller asynchronous and also created Gantt Chart.
- Ben: started the classification model.
- Dev and Luke: research.

A discussion was then had on what the final project will look like: one or more pieces of litter will be placed in front of the
robot and it would automatically detect and classify the litter, calculate the depth, convert it into instructions and finally 
place it into the correct box; the robot itself will not be moved for this project, but considerations will be put in place.
If there is time then the UI will be included in the final product.

Usage of AWS was brought up but quickly dismissed as it likely will not be used in the future, but is a potential option if the
system either requires a database or needs to offload work to nodes. 
Included in this discussion of efficiency and accuracy on the Raspberry Pi, a potential two-stage model was proposed to increase
accuracy with the trade-off of less efficiency if needed.

Due to the unique nature of this project (with little ability for user interaction without the UI), testing day will likely involve
asking others to act as if they were the operator, and we will prepare questions regarding what they would want from the system.


## Sprint Retrospective (MVP) / Team Reset:
The sprint retrospective started off by assigning roles to each team member (the details of this can be found in the [roles document](../roles.md).

A few points about our methodologies were then made:
- PR reviews have been quite slow, and we have had some PRs open for long periods of time.
- More (efficient) communication is needed, but our method of communication works well (Teams for important messages and Discord for discussions + calls).
- Work needs to speed up due to the incoming deadlines.
- The viva needs to have less technical content and be more focussed on the process.
- Work needs to be more closely related - solved by first focussing on integrating everything with the controller, then working together on other features.
- Quality of code is good but some conventions could be kept up better.


## Backlog Refinement:
Each team member needs to split up their tasks and assign them to sprints so that they can be used for backlog refinement.
