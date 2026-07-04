# Robotics Overview

This document contains the complete robotics system for a robot arm equipped with an advanced 3D coordinate system. The system provides precise control over the arm’s movements, automated pick-up functionality, and continuous calibration to reduce positioning errors. It also incorporates inverse kinematics to compute joint angles from target positions.

## Overview

The project consists of the following core components:

- **3D Coordinate System:**  
  Defines the robot arm's workspace and enables accurate positioning. Continuous experiments help reduce errors over time.

- **Arduino Modules:**  
  - *3D Coordinates Module:* Handles coordinate calculations using firmware (`module_3D_coordinates.ino`).  
  - *Auto Pick-Up Module:* Automates object pick-up via firmware (`auto_pick_up.ino`).

- **3D Coordinates Controller:**  
  Integrates coordinate data with the main controller, translating spatial information into motor commands.

- **Inverse Kinematics:**  
  A technique used to calculate the joint angles required to position the robot arm at a desired point in 3D space.

- **Documentation & Calibration:**  
  Detailed procedures and theory are provided in [3D_coordinates.md](Docs/3D_coordinates.md) and [3D_coordinates_controller.md](Docs/3D_coordinates_controller.md) to guide system calibration and improvement.

## Features

### **Precise Positioning and Inverse Kinematics:**

Our system leverages inverse kinematics to determine the exact joint configurations needed for the robot arm to reach a target position. The inverse kinematics function, `inverse_kinematics_3link(x, y, z)`, accepts target coordinates and computes the necessary joint angles. This is critical for translating spatial targets into actionable motor commands.

Below is an example of how to use the inverse kinematics function:

```python
# Example usage of the inverse kinematics function
x, y, z = 10.0, 15.0, 5.0  # Target position in 3D space
angles = inverse_kinematics_3link(x, y, z)
if angles is not None:
    print("Joint angles to reach target:", angles)
else:
    print("Target position is out of reach")
```

### **Automated Pick-Up:**
 
The auto_pick_up.ino firmware automates the pick-up process, enabling the robot arm to perform tasks without manual intervention.

### **System Integration**

Integrates data from the coordinate system and inverse kinematics computations with the main controller. This ensures that all computed angles are accurately translated into motor commands, enabling seamless operation.

### **Continuous Calibration**
	
Detailed explanations and calibration procedures are provided in 3D_coordinates.md to help users fine-tune the system and reduce errors during operation.

## Getting Started

### Hardware Setup
1.	Assemble the Tinkerkit Braccio Robot Arm following the provided schematics. It has two SR 311 Servo and four SR 431 Servo.
2.	Upload the firmware:
	-	module_3D_coordinates.ino for 3D coordinate calculations.
	-	auto_pick_up.ino for automated pick-up functionality.
3.	Install the camera mount if vision-based calibration is required.

### Software Setup
1.	Follow the instructions in 3D_coordinates_controller.md to integrate the controller with the 3D coordinate system.
2.	Refer to 3D_coordinates.md for calibration procedures and error reduction techniques.

### Running the System
1.	Power on the robot arm and verify that all modules are connected.
2.	Use the controller interface to command movements and execute the auto pick-up routine.
3.	Perform calibration as needed to ensure accurate operations.

## Issues & Solutions

During Projects, we encountered several technical challenges. Below are the key issues and their corresponding solutions:

### Inverse Kinematics Calculation Inaccuracies
	
 •	Issue:
The calculated joint angles from the inverse kinematics occasionally did not match the real-world positions, leading to inaccuracies during pick-up tasks.
	
 •	Solution:
Implemented a continuous calibration procedure by comparing computed angles with manually measured positions. Adjusted the inverse kinematics equations by incorporating error-offset constants derived from testing.

### Motor Movement Precision
	
 •	Issue:
The robot arm’s movements showed inconsistencies, particularly noticeable during precise pick-up actions.
	
 •	Solution:
Improved motor precision by fine-tuning the motor control parameters. Additionally, integrated smoothing algorithms within the control software to achieve more fluid motion.

### Performance Evaluation

To objectively assess the robotics system’s performance, we conducted multiple tests focusing on accuracy, pick-up success rate, and overall response speed. The results were as follows:

| Metric                  | Test Conditions                          | Result        |
|-------------------------|------------------------------------------|---------------|
| Positioning Accuracy    | 20 test points across workspace          | ± 1.5 cm      |
| Pick-up Success Rate    | 20 automated pick-up attempts            | 90% success   |
| Average Operation Speed | Full cycle (position → pick → place)     | 5 seconds     |

## Video
1. Auto Pick-up

https://github.com/user-attachments/assets/ab9459d8-cc2b-4e14-acf4-37c03dbc75ae

2. 3D Coordinates System
   
https://github.com/user-attachments/assets/32d742d0-6850-446f-837f-f7db5b62cd80

