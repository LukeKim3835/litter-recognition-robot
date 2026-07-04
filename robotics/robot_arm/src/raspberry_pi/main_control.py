from .servo_control import initialize_serial, move_arm, cleanup_serial
import cv2

def manual_servo_control(serial):
    """
    Controls the robotic arm manually with keyboard inputs.
    W: Move up, S: Move down, A: Move left, D: Move right, Q: Quit control.
    Args:
        serial (serial.Serial): The serial communication object for the robotic arm.
    """
    print("Manual control activated. Use W, A, S, D to control. Press Q to quit.")

    while True:
        key = cv2.waitKey(0) & 0xFF  # Wait indefinitely for a key press
        
        if key == ord('w'):  # Move up
            move_arm(serial, "MOVE UP")
        elif key == ord('s'):  # Move down
            move_arm(serial, "MOVE DOWN")
        elif key == ord('a'):  # Move left
            move_arm(serial, "MOVE LEFT")
        elif key == ord('d'):  # Move right
            move_arm(serial, "MOVE RIGHT")
        elif key == ord('q'):  # Quit control
            print("Exiting manual control.")
            break
        else:
            print("Invalid key. Use W, A, S, D to control, Q to quit.")

    cleanup_serial(serial)  # Clean up when done

# Example main function to initialize and start manual control
def main():
    serial = initialize_serial(port='/dev/ttyACM0', baudrate=9600)
    if serial:
        try:
            manual_servo_control(serial)
        finally:
            cleanup_serial(serial)
    else:
        print("Failed to initialize serial communication with the robotic arm.")

if __name__ == "__main__":
    main()

# TODO:
# Implement event-based camera and servo control based on detection results.
# Integrate object detection triggers to move the robotic arm.