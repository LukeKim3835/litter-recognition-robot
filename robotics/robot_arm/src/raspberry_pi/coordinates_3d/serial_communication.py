"""
Provides serial communication utilities for controlling a robotic arm via an Arduino.

"""

import time
import serial
import os

def is_running_in_ci():
    # Check for common CI environment variables
    return any(var in os.environ for var in ['CI', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME'])

def initialize_serial(port='/dev/ttyACM0', baud_rate=115200, timeout=0.5):
    try:
        ser = serial.Serial(port, baud_rate, timeout=timeout)
        time.sleep(2)  # Give Arduino time to reset or initialize
        return ser
    except Exception as e:
        print(f"[ERROR] Failed to open serial port: {e}")
        return None

def wait_for_ack(ser, expected="OK", timeout=3):
    if is_running_in_ci():
        timeout = 0.5
    """Wait for acknowledgment from serial device with mock detection."""
    # Validate serial interface
    required_attrs = ["in_waiting", "readline"]
    if not all(hasattr(ser, attr) for attr in required_attrs):
        raise TypeError(f"Invalid serial object - missing required attributes: {required_attrs}")

    start = time.time()
    while time.time() - start < timeout:
        if ser.in_waiting:
            try:
                # Explicitly handle byte decoding
                raw = ser.readline()
                line = raw.decode("utf-8").strip()
                if not is_running_in_ci():
                    print(f"[PY] Serial Line Received: {line}")
                
                if line == expected:
                    return True
            except (UnicodeDecodeError, AttributeError) as e:
                print(f"[PY] Decoding error: {str(e)}")
                continue
        time.sleep(0.01)  # Prevent tight loop
    
    return False

def send_angles(ser, angles):
    #print(f"send angles: {angles}")
  
    if not ser:
        print("[WARN] Serial connection not available.")
        return

    cmd = "MOVE {} {} {} \n".format(*angles)
    ser.write(cmd.encode('utf-8'))
    #print(f"[PY] Sent: {cmd.strip()}")
    if not wait_for_ack(ser, "OK", 10):
        print("[PY] No ACK for MOVE")

def send_base_rotation(ser, angle):
    cmd = f"BASE {angle}\n"
    ser.write(cmd.encode('utf-8'))
    if not wait_for_ack(ser, "OK", 3):
        print("[PY] No ACK for BASE")


def send_ik_angles(ser, angles):
    print(f"send ik angles: {angles}")
  
    if not ser:
        print("[WARN] Serial connection not available.")
        return

    cmd = "ANGLES {} {} {} {}\n".format(*angles)
    ser.write(cmd.encode('utf-8'))
    print(f"[PY] Sent: {cmd.strip()}")
    if not wait_for_ack(ser, "OK", 10):
        print("[PY] No ACK for MOVE")
    else:
        print("[PY] ACK for MOVE")


def send_grip(ser, angle):
   
    if not ser:
        print("[WARN] Serial connection not available.")
        return

    angle = max(min(angle, 180), 0)
    cmd = f"GRIP {angle}\n"
    ser.write(cmd.encode('utf-8'))
    #print(f"[PY] Sent: {cmd.strip()}")
    if not wait_for_ack(ser, "OK", 3):
        print("[PY] No ACK for GRIP")

def cleanup_serial(ser):
   
    if ser and ser.is_open:
        ser.close()
        #print("[INFO] Serial connection closed.")