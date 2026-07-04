import serial
import time

def initialize_serial(port='/dev/ttyACM0', baudrate=9600):
    """
    Initialize serial communication with Arduino connected to the robotic arm.
    Args:
        port (str): Serial port where Arduino is connected.
        baudrate (int): Baud rate for serial communication (default: 9600).
    Returns:
        ser (serial.Serial): Initialized serial communication object.
    """
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(2)  # Wait for the serial connection to initialize
        print(f"Serial communication initialized on port {port}")
        return ser
    except serial.SerialException as e:
        print(f"Failed to connect to Arduino: {e}")
        return None

def move_arm(ser, command):
    """
    Send a command to the Arduino to move the robotic arm.
    Args:
        ser (serial.Serial): The serial communication object.
        command (str): Command string to send to Arduino (e.g., "GRAB", "RELEASE", "MOVE 90").
    """
    if ser and ser.is_open:
        command += '\n'  # Append newline for Arduino to interpret end of command
        ser.write(command.encode())
        print(f"Command sent to Arduino: {command.strip()}")
        time.sleep(0.5)  # Wait for the command to be executed
    else:
        print("Serial connection not available. Check Arduino connection.")

def move_arm_by_angle(ser, angle):
    print(f"move arm by angle {angle}")
    angle_string = ""
    if angle < 0:
        angle_string += "-"
    angle_string += str(angle)
    angle_string += "q" # Append q for Arduino to interpret end of command (quit).
    for char in angle_string:
        write_command(ser, char)

def move_arm_to_angle(ser, angle):
    angle_string = "ROTATE "
    angle_string += str(angle)
    angle_string += "\n" # Append \n for Arduino to interpret end of command (quit).
    for char in angle_string:
        write_command(ser, char)


def move_arm_return(ser):
    write_command(ser, "r")

def write_command(ser, command):
    if ser and ser.is_open:
        ser.write(command.encode())
    else:
        print("Serial connection not available. Check Arduino connection.")

def cleanup_serial(ser):
    """
    Close the serial communication with Arduino.
    Args:
        ser (serial.Serial): The serial communication object to close.
    """
    if ser and ser.is_open:
        ser.close()
        print("Serial communication closed.")

# Example usage of commands
if __name__ == "__main__":
    # Initialize serial communication
    ser = initialize_serial(port='/dev/ttyUSB0', baudrate=9600)

    if ser:
        try:
            # Example commands to send to Arduino
            move_arm(ser, "MOVE 90")        # Move arm to a 90-degree position
            move_arm(ser, "GRAB")           # Command to grab an item
            move_arm(ser, "MOVE 0")         # Return arm to the initial position
            move_arm(ser, "RELEASE")        # Release the grabbed item
        finally:
            # Clean up and close communication
            cleanup_serial(ser)

# TODO:
# We have to test this with the hardware to verify its performance.
# Implement feedback handling for reliable command execution.