import serial
import time


arm = serial.Serial('/dev/cu.usbmodem14101', 115200, timeout=2)
time.sleep(2)  # Wait for serial initialization

def send_command(cmd):
    """
    Send the command string 'cmd' to the Arduino and wait a short time.
    """
    print("Sending:", cmd.strip())
    arm.write(cmd.encode())
    time.sleep(0.5)  # Wait for the command to be processed (adjust if necessary)

def power_on():
    """Turn the robot power on."""
    send_command("1\n")

def power_off():
    """Turn the robot power off."""
    send_command("0\n")

def go_home():
    """Move the robot arm to the vertical (home) position."""
    send_command("H\n")
    time.sleep(2)

def move_position(base, shoulder, elbow, wrist, wrist_rot, gripper, speed=200):
    """
    Move the robot arm to the specified angles:
    base, shoulder, elbow, wrist, wrist_rot, and gripper.
    Example: move_position(90, 90, 90, 90, 90, 73, 150)
    """
    cmd = f"P{base},{shoulder},{elbow},{wrist},{wrist_rot},{gripper},{speed}\n"
    send_command(cmd)
    time.sleep(0.5)

def pick_up_litter(base_angle):
    """
    Sequence for picking up litter at a given base angle.
    """
    move_position(base_angle, 45, 160, 10, 90, 73, speed=200)  

    move_position(base_angle, 45, 160, 10, 90, 0, speed=200)

    move_position(base_angle, 70, 30, 5, 90, 0, speed=200)  

    move_position(base_angle, 70, 30, 5, 90, 73, speed=200)

    move_position(base_angle, 45, 150, 10, 90, 73, speed=200)

def pick_up_litter_opposite(base_angle):

    move_position(base_angle, 135, 20, 170, 90, 73, speed=200)  

    
    move_position(base_angle, 135, 20, 170, 90, 0, speed=200)

    
    move_position(base_angle, 110, 160, 175, 90, 0, speed=200)  

   
    move_position(base_angle, 110, 160, 175, 90, 73, speed=200)

    
    move_position(base_angle, 45, 150, 10, 90, 73, speed=200)

def deposit_litter():
    """
    Sequence for depositing litter into the litter box (with base angle = 180°).
    """
    move_position(180, 60, 150, 30, 90, 73, 150)

    move_position(180, 60, 70, 10, 90, 73, 150)

    move_position(180, 60, 50, 10, 90, 0, 150)

    move_position(180, 60, 140, 10, 90, 0, 150)

if __name__ == "__main__":
     # power_on()

    go_home()

    
    pick_up_litter(base_angle=20)
   
    deposit_litter()
    
    #go_home()

    pick_up_litter_opposite(base_angle=120)

    deposit_litter()

    #go_home()

    
    pick_up_litter(base_angle=80)
    
    deposit_litter()
    
    go_home()

    # power_off()
