from stereo_vision.src import stereo_main
import time
from robotics.robot_arm.src.raspberry_pi import servo_control
from robotics.robot_arm.src.raspberry_pi.coordinates_3d import serial_communication, arm_control
import cv2
import numpy as np
from datetime import datetime

def display_frames_side_by_side(frame1, frame2, window_name="Side by Side Comparison"):
    """
    Create a side-by-side display of two frames
    
    Parameters:
    frame1, frame2 (numpy.ndarray): The two frames to display
    window_name (str): Name of the display window
    
    Returns:
    numpy.ndarray: The combined frame ready for display
    """
    # Check if images have the same height, if not, resize
    if frame1.shape[0] != frame2.shape[0]:
        # Resize the smaller image to match the height of the larger one
        height = max(frame1.shape[0], frame2.shape[0])
        if frame1.shape[0] < height:
            aspect_ratio = frame1.shape[1] / frame1.shape[0]
            new_width = int(aspect_ratio * height)
            frame1 = cv2.resize(frame1, (new_width, height))
        if frame2.shape[0] < height:
            aspect_ratio = frame2.shape[1] / frame2.shape[0]
            new_width = int(aspect_ratio * height)
            frame2 = cv2.resize(frame2, (new_width, height))
    
    # Concatenate the images horizontally
    combined_frame = np.hstack((frame1, frame2))
    return combined_frame

frame_processor = stereo_main.FrameProcessor(0,2)
frame_processor.setup_cameras()
frame_processor.setup_preprocessing()

base_angle = 1
angle_update = 5
dir = 1

serial = serial_communication.initialize_serial()

servo_control.move_arm_to_angle(serial, base_angle)

running = True

while running:
    frame1, frame2 = frame_processor.get_frames()
    #combined_frame = display_frames_side_by_side(frame1, frame2, window_name)
    now = datetime.now()
    prefix = now.strftime("%d_%m_%y_%H_%M_%S_") + f'{now.microsecond // 1000:03d}'
    fp1 = "collected_images/" + prefix + "f1.jpeg"
    fp2 = "collected_images/" + prefix + "f1.jpeg"


    cv2.imwrite(fp1, frame1)
    print(f"Saved to {fp1}")
    cv2.imwrite(fp1, frame1)
    print(f"Saved to {fp2}")


    
    # Display the combined frame
    #cv2.imshow(window_name, combined_frame)
        
    # Check for key press with a 100ms wait (this controls your update rate)
    key = cv2.waitKey(100)
    #if key == 27:  # ESC key to exit
    #    running = False

    if base_angle <= 0 or base_angle >=180:
        dir*=-1

    base_angle += angle_update*dir
    servo_control.move_arm_to_angle(serial, base_angle)
    time.sleep(0.5)