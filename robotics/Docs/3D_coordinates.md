# Python-Controlled Braccio Robot Arm with 3D Coordinate Inverse Kinematics

I added a 3D coordinate control feature to the Braccio robot arm. By integrating inverse kinematics (IK) based on a three-link model, the robot arm can be controlled using floor-referenced (x, y, z) coordinates provided via a Python interface. The computed joint angles are sent over serial communication to an Arduino, which drives the Braccio’s servos. The coordinates are based on centimeters.


## Features

1. **3D Coordinate Input:**
  - Users provide target coordinates relative to the floor.
  - The system converts these coordinates into joint angles that direct the robot arm’s motion.

2. **Three-Link Inverse Kinematics:**
  - The arm is modeled with three links:
    - **Link 1 (Shoulder to Elbow):** 12.5 cm
    - **Link 2 (Elbow to Wrist_ver):** 12.5 cm
    - **Link 3 (Wrist_ver to Gripper End):** 19.0 cm
  - In addition, the shoulder joint is mounted 7.5 cm above the floor, and horizontal offsets (BASE_OFFSET_X and BASE_OFFSET_Y) are applied to account for the physical layout of the robot.
  - A key constraint is that the final link (gripper) remains horizontal. This is achieved by enforcing the condition:
    - **Shoulder Angle + Elbow Angle + Wrist Angle = 0°**
    
    so that the wrist angle is determined as the negative sum of the shoulder and elbow angles.

3. **Pick-and-Dispose Routine:**
  - The system can perform an automated sequence where the robot arm moves to a target “litter” coordinate, grasps an object, moves to a predefined bin location to release it, and then returns to a scanning position.

4. **Bidirectional Serial Communication:**
  - The Python controller sends computed joint angles (and grip commands) to the Arduino using a simple text protocol.
  - The Arduino executes the commands using the Braccio library and sends an “OK” response after each command, ensuring that the commands are processed sequentially.

## System Overview

### Python Controller

- **Input:**  
  The user inputs target coordinates (x, y, z) relative to the floor.

- **Inverse Kinematics:**  
  The IK function processes the input coordinates by:
  - Adjusting the x and y values with horizontal offsets to account for the actual position of the shoulder relative to the robot’s base.
  - Adjusting the z-coordinate by subtracting the shoulder’s height (SHOULDER_OFFSET) so that the IK calculations use the shoulder’s reference frame.
  - Solving for the shoulder, elbow, and wrist angles using a full three-link kinematics model that respects the condition for a horizontal gripper.

- **Command Transmission:**  
  The calculated joint angles are formatted into a command string (e.g., “ANGLES 90 100 45 0 90 73”) and sent to the Arduino.  
  Grip commands (e.g., “GRIP 10”) are also sent when needed. The Python program waits for an “OK” response from the Arduino before proceeding to the next command.

### Arduino Firmware

- **Command Reception:**  
  The Arduino listens for serial commands. It distinguishes between “ANGLES” commands for general joint movements and “GRIP” commands for controlling the gripper.

- **Servo Control:**  
  Upon receiving an “ANGLES” command, the Arduino parses the six joint angles (base, shoulder, elbow, wrist_ver, wrist_rot, and gripper) and uses the Braccio library to move the servos accordingly.  
  For “GRIP” commands, it directly controls the gripper servo.

- **Feedback:**  
  After processing each command, the Arduino sends back an “OK” response so that the Python controller can proceed with the next command. This process was important because when Python sent multiple commands, the robot would execute only the first command and ignore the rest, causing the process to end prematurely. By receiving an “OK” signal from the Arduino, the robot was able to execute every command sent by Python, and the system worked successfully.

## Coordinate System Description

The project uses a three-dimensional Cartesian coordinate system defined as follows:

- **X-axis:** Represents the front/back direction of the robot (with positive X typically pointing forward).
- **Y-axis:** Represents the left/right direction.
- **Z-axis:** Represents height, with z = 0 at floor level.
- **Origin and Offsets:**
  - The input coordinates are given relative to the floor.
  - The shoulder joint is mounted 7.5 cm above the floor.
  - Additionally, horizontal offsets (BASE_OFFSET_X and BASE_OFFSET_Y, set to 5 cm each by default) are applied to the x and y coordinates to account for the physical displacement between the base servo and the shoulder joint.

For example, if a user inputs (20, 0, 5), the system internally adjusts the coordinates to account for the horizontal and vertical offsets before calculating the joint angles.

A diagram is attached below:  
![IMG_0989](https://github.com/user-attachments/assets/4fa601dd-6b7a-4760-a057-70d89fdcb31c)

## How It Works

1. **User Input:**  
   The user provides a target coordinate via the Python interface.

2. **IK Calculation:**  
   The Python controller adjusts the input values using the defined offsets and computes the required joint angles using the three-link IK model, ensuring that the gripper remains horizontal.

3. **Serial Communication:**  
   The computed angles are transmitted to the Arduino over a serial connection. The Arduino executes the movement and sends an “OK” response after each command. This process was important because when Python sent multiple commands,
   the robot would execute only the first command and ignore the rest, causing the process to end prematurely.
   By receiving an “OK” signal from the Arduino after each command, the Python controller was able to ensure that every command was executed sequentially, resulting in a fully functional system.

5. **Automated Routine:**  
   The pick-and-dispose routine directs the arm to:
   - Approach the target from above.
   - Lower to grasp the object.
   - Lift the object and move to the bin.
   - Release the object.
   - Return to the scanning position.

## Installation and Usage

1. **Arduino Firmware:**  
   Upload the provided Arduino sketch to your board using the Arduino IDE. Ensure that the Braccio library is installed and properly configured.

2. **Python Environment:**  
   Install Python 3 and the pySerial library:
   ```bash
   pip install pyserial
3.	Run the Controller:
   Execute the Python script and follow the prompts to enter target coordinates.
     ```bash
     pyhton3 3d_coordinate.py
