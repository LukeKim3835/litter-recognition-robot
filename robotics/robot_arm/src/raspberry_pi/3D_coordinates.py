import math
import time
import serial
import os

def is_running_in_ci():
    # Check for common CI environment variables
    return any(var in os.environ for var in ['CI', 'GITHUB_ACTIONS', 'GITLAB_CI', 'JENKINS_HOME'])

# ---------------------------------
# Robot Parameters
# ---------------------------------
L1 = 12.5  # Shoulder -> Elbow (cm)
L2 = 12.5  # Elbow -> Wrist_ver (cm)
L3 = 19.0  # Wrist_ver -> Gripper End (maintained horizontal) (cm)
SHOULDER_OFFSET = 5  # Vertical offset: distance from floor to shoulder joint (cm)
BASE_OFFSET_X = -5.0  # Horizontal offset for x-axis (cm)
BASE_OFFSET_Y = -4.0  # Horizontal offset for y-axis (cm)

def inverse_kinematics_3link(x, y, z_floor):
    """
    (x, y, z_floor): Coordinates relative to the floor (in cm).
    This function computes the inverse kinematics for a three-link model (L1, L2, L3)
    with the constraint that the final link (gripper) remains horizontal:
      - shoulder + elbow + wrist_ver = 0
    No horizontal or vertical offsets are applied.
    
    Returns:
      A tuple (base, shoulder, elbow, wrist_ver, wrist_rot, gripper)
      or None if the target is out of range.
    """
    # 1) Use x and y as provided (no horizontal offsets)
    x_adj = x - BASE_OFFSET_X
    y_adj = y - BASE_OFFSET_Y

    # 2) Compute the base angle (in degrees)
    # Note: atan2 returns an angle in the range -180° to 180°.
    base_deg = math.degrees(math.atan2(y, x))
    base_angle = 90 - base_deg
    if base_angle < 0:
        base_angle = 0
    if base_angle > 180:
        base_angle = 180

    # 3) Use z_floor directly (no vertical offset)
    z_local = z_floor - SHOULDER_OFFSET

    # 4) Compute the horizontal distance from x,y
    dist_xy = math.sqrt(x_adj * x_adj + y_adj * y_adj)

    # 5) Compute adjusted target coordinates for the 2-link system:
    #    X' = dist_xy - L3, Z' = z_local
    Xp = dist_xy - L3
    Zp = z_local

    # 6) Solve the 2-link inverse kinematics for links L1 and L2
    d = math.sqrt(Xp * Xp + Zp * Zp)
    if d > (L1 + L2):
        return None  # Target is unreachable

    # Compute the elbow angle
    num = (d * d - L1 * L1 - L2 * L2) / (2.0 * L1 * L2)
    if num < -1 or num > 1:
        return None
    theta2 = math.acos(num)
    elbow_deg = 180.0 - math.degrees(theta2)

    # Compute the shoulder angle
    alpha = math.atan2(Zp, Xp)
    num2 = (L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d)
    if num2 < -1 or num2 > 1:
        return None
    beta = math.acos(num2)
    shoulder_deg = math.degrees(alpha + beta)

    # 7) Compute the wrist_ver angle to maintain a horizontal gripper:
    #     (shoulder + elbow + wrist_ver = 0)  ==>  wrist_ver = - (shoulder + elbow)
    S = shoulder_deg
    E = elbow_deg
    W = -(S + E)

    # Clamp angles to the range 0° to 180°
    S = max(min(S, 180), 0)
    E = max(min(E, 180), 0)
    W = max(min(W, 180), 0)

    # Set default values for wrist_rot and gripper
    return (int(base_angle), int(S), int(E), int(W), 90, 73)

# ---------------------------------
# Arduino Serial Communication Utilities
# ---------------------------------

def wait_for_ack(ser, expected="OK", timeout=3):
    if is_running_in_ci():
        timeout = 0.5
    
    start = time.time()
    
    while time.time() - start < timeout:
        if ser.in_waiting:
            try:
                line = ser.readline().decode().strip()
                # print(f"[PY] 3D Coordinates: Received:", line)
                if line == expected:
                    return True
            except UnicodeDecodeError:
                continue
        time.sleep(0.01)  # Prevent tight loop
    return False

def send_angles(ser, angles):
    cmd = "MOVE {} {} {} {} {} {}\n".format(*angles)
    ser.write(cmd.encode('utf-8'))
    #print("[PY] Sent:", cmd.strip())
    if not wait_for_ack(ser, "OK", 3):
        print("[PY] No ACK for MOVE")

def send_grip(ser, angle):
    angle = max(min(angle, 180), 0)
    cmd = f"GRIP {angle}\n"
    ser.write(cmd.encode('utf-8'))
    #print("[PY] Sent:", cmd.strip())
    if not wait_for_ack(ser, "OK", 3):
        print("[PY] No ACK for GRIP")

# ---------------------------------
# pick_and_dispose Routine (3-Link Method)
# ---------------------------------
def pick_and_dispose(ser, tx, ty, tz, can_x, can_y, can_z, scan_x, scan_y, scan_z):
    """
    Example sequence:
      1) Approach the target from above: move to (tx, ty, tz+2)
      2) Lower to the target: move to (tx, ty, tz)
      3) Close the gripper (e.g., value 73 for closed)
      4) Return above the target: move to (tx, ty, tz+2)
      5) Move to above the bin: move to (can_x, can_y, can_z+2)
      6) Lower into the bin: move to (can_x, can_y, can_z)
      7) Open the gripper (e.g., value 10 for open)
      8) Move back above the bin: move to (can_x, can_y, can_z+2)
      9) Return to the scanning position: move to (scan_x, scan_y, scan_z)
    """

    def safe_move(x, y, z):
        angles = inverse_kinematics_3link(x, y, z)
        if angles is None:
            print("[WARN] Out of range or invalid!")
        else:
            send_angles(ser, angles)
            time.sleep(1)

    # 1. Approach from above (tz+2)
    safe_move(tx, ty, tz + 2)
    # 2. Lower to the target (tz)
    safe_move(tx, ty, tz)
    # 3. Close the gripper (73 = closed)
    send_grip(ser, 73)
    time.sleep(1)
    # 4. Return to above the target (tz+2)
    safe_move(tx, ty, tz + 2)

    # 5. Move to above the bin (can_z+2)
    safe_move(can_x, can_y, can_z + 2)
    # 6. Lower into the bin (can_z)
    safe_move(can_x, can_y, can_z)
    # 7. Open the gripper (10 = open)
    send_grip(ser, 10)
    time.sleep(1)
    # 8. Move back above the bin (can_z+2)
    safe_move(can_x, can_y, can_z + 2)
    # 9. Return to the scanning position
    safe_move(scan_x, scan_y, scan_z)

def main():
    ser = serial.Serial('/dev/cu.usbmodem11401', 115200, timeout=0.5)
    time.sleep(2)

    # Test positions (floor-based)
    trash_can_x, trash_can_y, trash_can_z = (0, 25, 7)
    scan_x, scan_y, scan_z = (20, 0, 10)

    #print("=== 3-Link IK Example (Last link horizontal) ===")
    #print("Coordinates (X, Y, Z) are floor-based.")

    while True:
        line = input("Enter litter X Y Z (e.g., '10 0 3'), blank to exit: ").strip()
        if not line:
            print("Exiting")
            break
        parts = line.split()
        if len(parts) != 3:
            print("Please enter three values for X, Y, and Z.")
            continue

        try:
            tx, ty, tz = map(float, parts)
        except ValueError:
            print("Please enter numbers.")
            continue
            
        pick_and_dispose(ser, tx, ty, tz,
                         trash_can_x, trash_can_y, trash_can_z,
                         scan_x, scan_y, scan_z)

    ser.close()

if __name__ == "__main__":
    main()
