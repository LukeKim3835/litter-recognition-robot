"""
Demonstrates how to use the modularized robotics code within a main controller script.
"""

import time

# Import from our new modules
from .serial_communication import (
    initialize_serial,
    cleanup_serial
)
from .arm_control import (
    pick_and_dispose,
    safe_move
)

def main():
    print("Initializing serial connection...")
    ser = initialize_serial(port='/dev/cu.usbmodem11401')  # Adjust port as needed
    if not ser:
        print("[ERROR] Could not establish serial connection. Exiting.")
        return

    try:
        user_input = input("Enter target coordinates (X Y Z): ")
        parts = user_input.strip().split()
        if len(parts) != 3:
            print("Please enter three values for x, y, and z.")
            return
        target_x, target_y, target_z = map(float, parts)
        
        # Example coordinates (floor-based)
        trash_can_x, trash_can_y, trash_can_z = (0, 25, 7)
        scan_x, scan_y, scan_z = (20, 0, 10)

        safe_move(ser, 10, 15, 5)
        print("Picking and disposing an item...")
        pick_and_dispose(
            ser,
            tx=target_x, ty=target_y, tz=target_z,
            can_x=trash_can_x, can_y=trash_can_y, can_z=trash_can_z,
            scan_x=scan_x, scan_y=scan_y, scan_z=scan_z
        )

    except KeyboardInterrupt:
        print("[INFO] Interrupted by user.")
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
    finally:
        cleanup_serial(ser)
        print("Shut down complete.")

if __name__ == "__main__":
    main()