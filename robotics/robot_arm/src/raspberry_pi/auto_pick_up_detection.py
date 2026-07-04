import serial
import time

arm = serial.Serial('/dev/cu.usbmodem14101', 115200, timeout=2)
time.sleep(2)

def send_command(cmd):
    print("Sending:", cmd.strip())
    arm.write(cmd.encode())
    time.sleep(0.5)

def go_home():
    send_command("H\n")
    time.sleep(2)

def move_position(base, shoulder, elbow, wrist, wrist_rot, gripper, speed=200):
    cmd = f"P{base},{shoulder},{elbow},{wrist},{wrist_rot},{gripper},{speed}\n"
    send_command(cmd)
    time.sleep(0.5)

def pick_up_litter(base_angle):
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
    move_position(180, 60, 150, 30, 90, 73, speed=200)
    move_position(180, 60, 70, 10, 90, 73, speed=200)
    move_position(180, 60, 50, 10, 90, 0, speed=200)
    move_position(180, 60, 140, 10, 90, 0, speed=200)

def detect_litter(current_angle):
    response = input(f"Litter detected at scanning angle {current_angle}? (y/n): ")
    return response.strip().lower().startswith("y")

def scanning_routine():
    #need fix
    detection_offset = 7
    for angle in range(0, 180, 10):
        print(f"\nScanning at base angle: {angle}°")
        move_position(angle, 90, 90, 90, 90, 73, speed=200)
        time.sleep(0.5)
        if detect_litter(angle):
            print("Litter detected!")
            pickup_angle = angle - detection_offset
            print(f"Adjusted pickup angle: {pickup_angle}°")
            pick_up_litter(pickup_angle)
            deposit_litter()
            print(f"Returning to scanning angle: {angle}°")
            move_position(angle, 90, 90, 90, 90, 73, speed=200)
            time.sleep(0.5)
        else:
            print("No litter detected at this angle.")

if __name__ == "__main__":
    go_home()
    scanning_routine()
    go_home()
