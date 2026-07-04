# Integrated 3D Coordinates System Documentation

This document explains how code work together and how `main.py` integrates them:

1. **`inverse_kinematics.py` (Python)**
2. **`serial_communication.py` (Python)**
3. **`arm_control.py` (Python)**
4. **`main.py` (Python)**
5. **`module_3D_coordinates.ino` (Arduino)**

---

## 1. **Overview**

- Each Python file focuses on a specific set of responsibilities:
  - **`inverse_kinematics.py`**: Inverse kinematics math.
  - **`serial_communication.py`**: Low-level serial messaging to/from the Arduino.
  - **`arm_control.py`**: High-level arm control routines (e.g., pick-and-dispose sequences).
  - **`main.py`**: controls everything, initializing serial communication, parsing inputs, and calling the arm control routines.

---

## 2. **Explanation of each file**

### A. `inverse_kinematics.py`
- **Purpose**: Provides the inverse kinematics (IK) logic for a 3-link arm.
- **Key Function**:  
  - `solveIK(...)`: Given `(x, y, z)`, calculates the joint angles needed for the base, shoulder, elbow, and wrist.
- **Integration**:
  - Called by other modules (e.g., `arm_control.py`) to compute the angles before sending them to the Arduino.

### B. `serial_communication.py`
- **Purpose**: Manages the serial connection between the Python controller and the Arduino.
- **Key Functions**:
  1. `initialize_serial(port, baud_rate, timeout)`: Opens a serial port.
  2. `send_angles(ser, angles)`: Sends six angles (base, shoulder, elbow, wrist_ver, wrist_rot, gripper).
  3. `send_grip(ser, angle)`: Sends a single angle for the gripper.
  4. `cleanup_serial(ser)`: Closes the serial port.
- **Integration**:
  - Used by `arm_control.py` to transmit commands to Arduino.
  - `main.py` calls it to initialize/cleanup the serial connection.

### C. `arm_control.py`
- **Purpose**: Contains higher-level routines to move the robotic arm and pick_and_dispose feature
- **Key Functions**:
  1. `safe_move(ser, x, y, z)`:  
     - Calls the inverse kinematics function to compute angles for `(x, y, z)`.  
     - Sends these angles to the Arduino (via `serial_communication.py`).
  2. `pick_and_dispose(ser, tx, ty, tz, can_x, can_y, can_z, scan_x, scan_y, scan_z)`:  
     - A sequence for picking an litters at `(tx, ty, tz)` and disposing of it in a bin at `(can_x, can_y, can_z)`, then returning to `(scan_x, scan_y, scan_z)`.
- **Integration**:
  - Uses `inverse_kinematics.py` to calculate angles.
  - Uses `serial_communication.py` to send angles to Arduino.
  - Typically called from `main.py` to perform arm operations.

### D. `main.py`
- **Purpose**: The main script that initializes the system, gets input (e.g., coordinates), and control all actions.
- **Typical Flow**:
  1. Calls `initialize_serial(...)` from `serial_communication.py` to open serial connection.
  2. Gathers `(x, y, z)` (either from user input or from a vision system).
  3. Calls `safe_move(...)` or `pick_and_dispose(...)` from `arm_control.py`.
  4. Cleans up via `cleanup_serial(...)` before exiting.
- **Integration**:
  - Imports and uses `serial_communication.py` to handle serial I/O.
  - Imports and uses `arm_control.py` to run high-level arm commands.

### E. `module_3D_coordinates.ino` (Arduino)
- **Purpose**:  
  - Receives serial commands like `"MOVE X Y Z"` or `"GRIP angle"` and moves the robotic arm accordingly using the Braccio library.
- **Key Components**:
  1. **Setup**: Initializes the serial port and the Braccio library.
  2. **Loop**:  
     - Reads incoming strings from serial.  
     - Calls `processCommand(...)` to handle `"MOVE"` or `"GRIP"`.
  3. **Functions**:
     - `processCommand(command)`: Determines if the command is `"MOVE"` or `"GRIP"`.
     - `executeMoveCommand(command)`:  
       - Uses `parseMoveCommand(...)` to extract `(x, y, z)`.  
       - Calls `solveIK(...)` for inverse kinematics.  
       - Invokes `Braccio.ServoMovement(...)` to control the servos.  
     - `executeGripCommand(command)`: Sets the gripper servo angle.
     - `parseMoveCommand(command, x, y, z)`: Extracts `(x, y, z)` from the string.
     - `solveIK(...)`: Implements IK logic directly on Arduino.
- **Integration**:
  - Responds to commands sent by Python via serial.
  - Returns `"OK"` or error messages back to Python.

---

## 3. **How `main.py`  controls Everything**

1. **Initialization**:  
   - `main.py` opens a serial port to Arduino (`initialize_serial`).
2. **User or Sensor Input**:  
   - `main.py` retrieves coordinates `(x, y, z)` (by user input or vision).
3. **High-Level Command**:  
   - `main.py` calls `safe_move(...)` or `pick_and_dispose(...)` in `arm_control.py`.
4. **Inverse Kinematics & Serial Transmission**:  
   - `arm_control.py` calls `inverse_kinematics.py` for angle computation.  
   - Then it calls `serial_communication.py` to send angles to Arduino.
5. **Arduino Execution**:  
   - `module_3D_coordinates.ino` receives `"MOVE x y z"` or `"GRIP angle"`.  
   - Parses and calls `solveIK(...)` if needed.  
   - Moves the servos with `Braccio.ServoMovement(...)`.
6. **Cleanup**:  
   - `main.py` calls `cleanup_serial(...)` upon completion.

---

## 4. **Recommendation for Integrating into Controller**

1. **Initialization**  
   - In `SystemManager.setup_robotics()`, use `serial_communication.initialize_serial(...)` to open the serial connection.
   - Make sure store this connection (e.g., `self.serial`).

2. **Arm Movement**  
   - Whenever code decides an litter needs to be picked up (e.g., after detecting a bounding box):
     - Convert screen coordinates to real-world `(x, y, z)`.
     - Call `arm_control.safe_move(self.serial, x, y, z)` to move there.
     - Or use `arm_control.pick_and_dispose(...)` for a complete pick-and-drop sequence.

3. **Error Handling**  
   - If a location is out of range, `inverse_kinematics.py` can return `None` (or a failed condition).
   - Ensure check for this and avoid sending invalid angles for robot arm's safety.

4. **Cleanup**  
   - In `SystemManager.shut_down()`, call `serial_communication.cleanup_serial(self.serial)`.

With this setup, controller class (`SystemManager`) may manage the higher-level logic, while the robotics modules handle the arm movement. 
