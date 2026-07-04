"""
Provides higher-level routines for controlling and sequencing the robotic arm tasks 
             (e.g., picking an litter and disposing of it).
"""

import time
from .inverse_kinematics import inverse_kinematics_3link, simple_inverse_kinematics
from .serial_communication import send_angles, send_grip, send_ik_angles, initialize_serial, send_base_rotation

def safe_move(ser, x, y, z):
    """
    Compute and send the angles needed to move the arm to (x, y, z) in floor coordinates.

    Args:
        ser (serial.Serial): The serial connection to the Arduino.
        x (float): back-front target X coordinate (cm).
        y (float): left-right target Y coordinate (cm).
        z (float): up-down target Z coordinate (cm).
    
    Returns:
        None
    """
    #angles = inverse_kinematics_3link(x, y, z)
    angles = simple_inverse_kinematics(x, y, z)
    if angles is None:
        print("[WARN] Target is out of range or invalid IK solution.")
        return
    
    print(f"ROBOTICS: ik for {x,y,z} calculated as {angles}")

    # Send angles to the Arduino
    send_ik_angles(ser, angles)
    time.sleep(1)  # A small delay to allow movement before the next command

def pick_and_dispose(ser, tx, ty, tz, can_x, can_y, can_z, scan_x, scan_y, scan_z):
    tz = 0
    tx = min(30, tx) #17
    # Step 1: Approach from above
    #print(f"ROBOTICS: move({tx, ty, tz + 2.0})")
    safe_move(ser, tx, ty, tz + 2.0)
    # Step 2: Lower to target
    #print(f"ROBOTICS: move({tx, ty, tz})")
    safe_move(ser, tx, ty, tz)
    # Step 3: Close gripper
    #print(f"ROBOTICS: grip(73)")
    send_grip(ser, 73)
    time.sleep(1)
    # Step 4: Return above target
    #print(f"ROBOTICS: move({tx, ty, tz + 2.0})")
    safe_move(ser, tx, ty, tz + 2.0)


    bin_angles = (90, 55, 150, 170, 90, 73)
    send_ik_angles(ser, bin_angles)
    bin_angles_drop = (90, 55, 150, 170, 90, 10)
    send_ik_angles(ser, bin_angles_drop)
    send_grip(ser, 10)
    time.sleep(1)

    """
    # Step 5: Move above bin
    print(f"ROBOTICS: move({can_x, can_y, can_z + 2.0})")
    safe_move(ser, can_x, can_y, can_z + 2.0)
    # Step 6: Lower into bin
    print(f"ROBOTICS: move({can_x, can_y, can_z})")
    safe_move(ser, can_x, can_y, can_z)
    # Step 7: Open gripper
    print(f"ROBOTICS: grip(10)")
    send_grip(ser, 10)"
    time.sleep(1)
    # Step 8: Move back above bin
    safe_move(ser, can_x, can_y, can_z + 2.0)"
    """
    
    # Step 9: Return to scanning position
    safe_move(ser, scan_x, scan_y, scan_z)
    log_collected()



def pick_and_dispose_straight_line(ser, tx, ty, tz, can_x, can_y, can_z, scan_x, scan_y, scan_z):
    tz = 0
    tx = min(30, tx) #17
    ty = 0
    # Step 1: Approach from above
    #print(f"ROBOTICS: move({tx, ty, tz + 2.0})")
    safe_move(ser, tx, ty, tz + 2.0)
    # Step 2: Lower to target
    #print(f"ROBOTICS: move({tx, ty, tz})")
    safe_move(ser, tx, ty, tz)
    # Step 3: Close gripper
    #print(f"ROBOTICS: grip(73)")
    send_grip(ser, 73)
    time.sleep(1)
    # Step 4: Return above target
    #print(f"ROBOTICS: move({tx, ty, tz + 2.0})")
    safe_move(ser, tx, ty, tz + 2.0)


    bin_angles = (0, 90, 170, 170, 90, 73)
    send_ik_angles(ser, bin_angles)
    bin_angles_drop = (0, 90, 170, 170, 90, 10)
    send_ik_angles(ser, bin_angles_drop)
    send_grip(ser, 10)
    time.sleep(1)

    """
    # Step 5: Move above bin
    print(f"ROBOTICS: move({can_x, can_y, can_z + 2.0})")
    safe_move(ser, can_x, can_y, can_z + 2.0)
    # Step 6: Lower into bin
    print(f"ROBOTICS: move({can_x, can_y, can_z})")
    safe_move(ser, can_x, can_y, can_z)
    # Step 7: Open gripper
    print(f"ROBOTICS: grip(10)")
    send_grip(ser, 10)"
    time.sleep(1)
    # Step 8: Move back above bin
    safe_move(ser, can_x, can_y, can_z + 2.0)"
    """
    
    # Step 9: Return to scanning position
    scan_angles = (0, 90, 0, 170, 90, 10)
    send_ik_angles(ser, scan_angles)
    log_collected()




def log_collected():
    import requests
    import json
    obj = {
        "type": "litter_collection",
        "class_label": "Paper",
        "image": "base64_encoded_image_data"
        }
    url = "https://aqueous-tor-80385-c9347c635be8.herokuapp.com/log_recieve"
    resp = requests.post(url, json.dumps(obj))
    #print(resp)
    #print(resp.text)
    t = resp.text
    print(t[:10000])


def rotate_base(ser, angle):
    """
    Rotate the robot base by the given angle.
    """
    send_base_rotation(ser, angle)


if __name__ == "__main__":
    """
    Notes:
     - Robot does not always return fully to the starting position, which makes further commands inconsistent.
     - Robot base rotation does not always make it to the written base position.
    """


    ser = initialize_serial()

    time.sleep(5)
    
    #safe_move(ser, 0, -10, 3)
    #time.sleep(2)
    #safe_move(ser, 0, -15, 3)
    #time.sleep(2)
    #safe_move(ser, 0, -20, 3)
    #time.sleep(2)
    #safe_move(ser, 0, -25, 3)
    #time.sleep(2)
    #safe_move(ser, 0, -30, 3)
    #time.sleep(2)
    while True:
        inp = input()
        if inp == "q":
            break
        #coords = tuple(map(int, inp.split(" ")))
        #print(coords)
        #safe_move(ser, coords[0], coords[1], coords[2])
        #send_ik_angles(ser, angles)
        rotate_base(ser, float(inp))
        time.sleep(2)

    """
    
    send_ik_angles(ser, (15,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (30,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (45,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (60,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (75,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (90,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (105,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (120,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (135,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (150,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (165,90,90,0,90,73))
    time.sleep(0.5)

    send_ik_angles(ser, (180,90,90,0,90,73))
    time.sleep(0.5)    
    """
