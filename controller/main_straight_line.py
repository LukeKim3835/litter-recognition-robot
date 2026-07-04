# Standard
import argparse
import threading
from datetime import datetime
import requests
from queue import Queue
import math
import time
from pathlib import Path
import logging
import yaml
import base64
from threading import Thread
import os

# Third-Party
import numpy as np
import matplotlib as plt
import cv2

# Local
from litter_analysis import main as la_main
# from robotics.robot_arm.src.raspberry_pi import main_control as robotics_mc, servo_control as robotics_sc
from robotics.robot_arm.src.raspberry_pi.coordinates_3d import serial_communication, arm_control
from robotics.robot_arm.src.raspberry_pi import servo_control
from stereo_vision.src import stereo_main
from controller.logger import Logger


def get_project_root() -> Path:
    current_path = Path(os.getcwd()).resolve()  # Start from the current file's directory.
    # Continue loop until example root level files/directories found.
    while not (current_path / 'requirements.txt').exists() and not (current_path / 'controller').exists():
        current_path = current_path.parent  # Go up one level
        if current_path == current_path.parent:  # If we've reached the root (no parent)
            raise FileNotFoundError("Project root not found.")
    return Path(current_path).resolve()


class SystemManager:
    def __init__(self, pt_path="../litter_analysis/yolo_taco_model_classification.pt", config_path=str(get_project_root()) + "/controller/controll_config.yaml", send_stream=True, frame_processor: stereo_main.FrameProcessor = None, cnn_model: la_main.TacoPredictor = None):
        if cnn_model:
            self.cnn_model = cnn_model
        else:
            self.cnn_model = la_main.TacoPredictor(pt_path)
        if frame_processor:
            self.frame_processor = frame_processor
        else:
            self.frame_processor = stereo_main.FrameProcessor(0, 2)
        self.logger = Logger()
        self.args = []
        self.process_videos = True

        self.serial = None

        self.direction = 1 # Right = 1, Left = -1
        self.current_angle = 0 # Whilst the angle is technically 90, the code uses -90 <= x <= 90.
        self.scanning_radius = 12 # Distance the arm should return to after each piece of litter is collected.
        self.scan_increment = 25 # Angle in degrees to rotate by when scanning.
        self.z = 5 # Fixed Z (Up/Down) coordinate the arm should return to after each piece of litter is collected.
        self.bin_coords = (-15, -15, 5)

        # Shared variables with a lock.
        self.frames = ()
        self.depth_map = None
        self.bbox_buffer = Queue()
        self.bbox_lock = threading.Lock()
        self.bbox_condition = threading.Condition(self.bbox_lock)
        self.optimal_bbox = ()
        self.log_data = {}
        # Initialise all of the headers in the dictionary.
        for header in self.logger.get_headers():
            self.log_data[header] = None

        self.lock = threading.Lock()

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        self.interface_url = config["interface_url"]
        self.api_key = config["api_key"]
        
        # Video streaming settings
        self.stream_enabled = True
        self.send_stream = send_stream
        self.stream_fps = 3  # 1 frame per second
        self.stream_thread = None
        self.last_frame_time = 0
        
        # Set up logging
        self.setup_logging()
        
    def setup_logging(self):
        """Configure logging based on command-line arguments"""
        log_level = getattr(self.args, 'log_level', 'WARNING')
        numeric_level = getattr(logging, log_level.upper(), logging.WARNING)
        
        logging.basicConfig(
            level=numeric_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        self.log = logging.getLogger(__name__)
        self.log.debug("Logging initialized at level: %s", log_level)

    def parse_arguments(self) -> argparse.Namespace:
        parser = argparse.ArgumentParser(description="Run inference on input images.")
        parser.add_argument("--output_dir", default="../data/runs/detect/exp", help="Directory to save results")
        parser.add_argument("--recalibrate", action='store_true', help="Trigger camera recalibration")
        parser.add_argument("--show-calibration-score", action='store_true', help="Toggle display calibration score")
        parser.add_argument("--visualise-maps", action='store_true', help="Toggle visualisation of maps")
        parser.add_argument("--log-level", default="WARNING", choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                         help="Set the logging level")
        parser.add_argument("--stream", action='store_true', help="Enable video streaming to Django site")
        parser.add_argument("--stream-fps", type=float, default=1.0, help="Frames per second for video streaming")
        self.args = parser.parse_args()
        self.setup_logging()  # Setup logging after parsing arguments
        
            
        return self.args

    def setup_cameras(self) -> None:
        self.log.info("Setting up cameras")
        self.frame_processor.setup_cameras()
        self.frame_processor.setup_preprocessing(
            recalibrate=self.args.recalibrate, 
            show_calibration_score=self.args.show_calibration_score)

    def setup_robotics(self):
        self.log.info("Setting up robotics communication")
        serial = serial_communication.initialize_serial()
        if serial:
            self.serial = serial
            self.log.debug("Serial communication initialized successfully")
        else:
            self.log.warning("Failed to initialize serial communication")

    def compute_depth_map(self):
        self.log.debug("STEREO_VISION: start compute depth")
        if len(self.frames) > 0:
            start_time = datetime.now()
            temp_map = self.frame_processor.compute_depth_map(visualise_map=self.args.visualise_maps)
            self.log_data['depth_time'] = datetime.now() - start_time

            with self.lock:
                self.depth_map = temp_map
                with self.bbox_lock:
                    # In case this is reached after the buffer has been filled, the robotics thread needs to be woken up.
                    self.bbox_condition.notify()

        self.log.debug("STEREO_VISION: end compute depth")

    def run_inference(self):
        self.log.debug("LITTER_ANALYSIS: start inference")
        self.frames = self.frame_processor.get_frames()
        if len(self.frames) > 0:

            detection_dir = Path("detections")
            detection_dir.mkdir(exist_ok=True)
            
            # Get current timestamp for unique filenames
            timestamp = int(time.time() * 1000)  # Milliseconds since epoch
            
            # Clone the original frame so we don't modify it
            detection_count = 0

            start_time = datetime.now()
            lf,rf = self.frames
            boxes = self.cnn_model.predict(lf)
            print(f"From one frame detected {len(boxes)} bounding boxs, at: {[b['midpoint'] for b in boxes]}.")
            if len(boxes) != 0:
                self.log.info("---------------------------------")
                self.log.info("--------LITTER DETECTED---------")
                self.log.info("---------------------------------")

            self.log_data['inference_time'] = datetime.now() - start_time
            self.log_data['classification'] = None
            self.log_data['litter_count'] = len(boxes)

            for i, box in enumerate(boxes):                    
                print(f"Box {i}: {box}")
                # Get a copy of the original frame for this detection
                # detection_img = lf.copy()
                if isinstance(lf, np.ndarray):
                    detection_img = lf.copy()
                else:
                    print(lf)
                    print("lf is not a NumPy array, cannot use .copy()")
                    return
                    # raise TypeError("lf is not a NumPy array, cannot use .copy()")
                
                # Get midpoint coordinates
                midpoint_x, midpoint_y = box["midpoint"]
                
                # Draw the midpoint as a circle (red color, radius 5, thickness -1 for filled)
                cv2.circle(detection_img, (int(midpoint_x), int(midpoint_y)), 5, (0, 0, 255), -1)
                
                # Draw the bounding box if available in the box dict
                if "x1" in box and "y1" in box and "x2" in box and "y2" in box:
                    cv2.rectangle(detection_img, 
                                (int(box["x1"]), int(box["y1"])), 
                                (int(box["x2"]), int(box["y2"])), 
                                (0, 255, 0), 2)
                
                # Create unique filename with timestamp and index
                filename = f"detection_{timestamp}_{detection_count}.jpg"
                filepath = detection_dir / filename
                
                # Save the image
                cv2.imwrite(str(filepath), detection_img)
                detection_count += 1

            with self.bbox_lock:
                # Enqueue all of the boxes to the buffer.
                [self.bbox_buffer.put(box) for box in boxes]
                self.bbox_condition.notify() # Wake up the robotics thread.
        self.log.debug("LITTER_ANALYSIS: end inference")

    def robotics_task(self):

        print(f"Base Rotation: {self.current_angle}")
        
        self.log.debug("ROBOTICS: start robotics")
        start_time = datetime.now()
        """
        angle_increment = self.direction * self.scan_increment
        new_angle = self.current_angle + angle_increment
        # When scanning, if the new angle is out of range for the robot arm, switch the direction.
        if new_angle > 180 or new_angle < 0:
            self.direction *= -1
            angle_increment *= -1
            new_angle = self.current_angle + angle_increment
        """

        self.log.debug("ROBOTICS: compute inference bbox")
        self.compute_inference_bbox()
        self.log.debug("ROBOTICS: end computer inference bbox")
        if not self.optimal_bbox or len(self.optimal_bbox.get("midpoint", ())) == 0: 
            self.log.info("ROBOTICS: INFO - Optimal bounding box not found.")
            #self.log.info(f"ROBOTICS: CONTROL - move_arm_to_angle({new_angle})")
            #servo_control.move_arm_to_angle(self.serial, new_angle)
            #self.current_angle = new_angle
            self.log_data['robotics_time'] = datetime.now() - start_time
            return
        
        else:
            self.log.debug(f"self.optimal_bbox: {self.optimal_bbox}")
            X, Y, Z = self.get_3d_coordinates(self.optimal_bbox["midpoint"][0], self.optimal_bbox["midpoint"][1]) 
            self.log.debug(f"X, Y, Z: {X, Y, Z}")
            self.log.info("ROBOTICS: INFO - 3D Coordinates are: %s %s %s", Y, X, Z) #(left-right, up-down, front-back)

            """ 
            The coordinates returned follow OpenCV's guidelines (X = Left/Right, Y = Up/Down, Z = Forwards/Backwards).
            However, the robotics requires a different guideline (X = Forwards/Backwards, Y = Left/Right, Z = Up/Down).
            Offsets are automatically dealt with. 
            """
            can_x, can_y, can_z = self.bin_coords
            scan_x, scan_y, scan_z = self.get_scan_position(self.current_angle)
            self.log.info(f"ROBOTICS: CONTROL - pick_and_dispose({(Y, X, Z, can_x, can_y, can_z, scan_y, scan_x, scan_z)})")

            arm_control.pick_and_dispose_straight_line(self.serial, Y, X, Z, can_y, can_x, can_z, scan_x, scan_y, scan_z)
            self.log_collected_litter(self.optimal_bbox["class"])

            self.optimal_bbox = None # This litter has been processed
            # servo_control.move_arm_by_angle(self.serial, angle_increment) # This shouldn't rotate unless no litter is left.
        #self.current_angle = new_angle

        self.log_data['robotics_time'] = datetime.now() - start_time

    def process_frame(self):
        self.log.debug("----------")
        self.log.debug("CONTROLLER: process new frame")
        # Capture the frames synchronously first.
        self.frames = self.frame_processor.get_frames()

        if not self.frames:
            self.log.error("Failed to retrieve frames")
            raise ValueError("Failed to retrieve frames.")

        # Start threads for asynchronous tasks.
        processing_threads = [
            threading.Thread(target=self.compute_depth_map),
            threading.Thread(target=self.run_inference),
        ]
        # Start all of the threads.
        for thread in processing_threads:
            thread.start()
        # Wait until all of the threads have finished processing.
        for thread in processing_threads:
            thread.join()

        self.robotics_task()

        self.logger.log_csv(self.log_data)
        self.log.debug("CONTROLLER: end process frame")
        self.log.debug("---------------")


    def print_response(self, response):
        """
        Robustly print response content regardless of type (JSON, text, HTML, etc.)
        
        Args:
            response: requests.Response object
        """
        #print(f"Status Code: {response.status_code}")
        #print(f"Headers: {dict(response.headers)}")
        
        # Try to parse as JSON first
        try:
            json_data = response.json()
            print("JSON Response:")
            print(json_data)
            return
        except ValueError:
            # Not JSON, continue to other formats
            pass
        
        # Check content type
        content_type = response.headers.get('Content-Type', '')
        
        # Handle based on content type or try to guess
        if 'text/html' in content_type:
            print("HTML Response (first 500 chars):")
            print(response.text[:500] + ('...' if len(response.text) > 500 else ''))
        elif 'text/plain' in content_type:
            print("Text Response:")
            print(response.text)
        else:
            # Try to guess or just print as text with length limit
            if len(response.content) > 1000:
                print(f"Binary or long response ({len(response.content)} bytes), first 500 chars:")
                print(response.text[:500] + '...')
            else:
                print("Response content:")
                print(response.text)

    def get_robot_active(self):
        try:
            url = f"{self.interface_url}/get_robot_active?api_key={self.api_key}"
            print(url)
            response = requests.get(url)
            print(f"Status Code: {response.status_code}")
            self.print_response(response)
            
            # Only try to access json if we got a successful response
            if response.status_code == 200:
                try:
                    active = response.json()["active"]
                    print(f"Robot active: {active}")
                    return active
                except (ValueError, KeyError) as e:
                    print(f"Error parsing response: {e}")
                    return True  # Default to active if we can't parse
            else:
                return True  # Default to active if request failed
        except Exception as e:
            print(f"Error getting robot active: {e}")
            return True
        

    def process_video_feeds(self):
        # Start video streaming if enabled
        print("Processing video feeds:")
        print("--------------------------------")
        print(self.stream_enabled)
        print("--------------------------------")
        if self.stream_enabled and self.send_stream:
            print("Starting video stream")
            self.start_video_stream()
            
        # Main processing loop.
        while self.process_videos:
            while not self.get_robot_active():
                time.sleep(1)
                if self.stream_enabled:
                    self.stop_video_stream()
            if not self.stream_enabled and self.send_stream:
                self.start_video_stream()
            try:
                self.process_frame()
                with self.bbox_lock:
                    self.bbox_buffer = Queue() # Reset the queue.
            except Exception as e:
                self.log.error(f"Error during video feed processing: {e}", exc_info=True)
                self.process_videos = False
                break

    def show_box(self, bbox):
        _, ax = plt.subplots(1, 1, figsize=(12, 8))
        ax.imshow()
        ax.plot(bbox.midpoint[0], bbox.midpoint[1], 'rx', markersize=10, label='Midpoint')
        ax.set_title("Litter Detection")
        ax.axis("off")
        plt.show()

    def get_3d_coordinates(self, cx, cy) -> tuple[np.float32, np.float32, np.float32]:
        """
        params:
            - cx: pixel along x axis
            - cy: pixel along y axis

        returns:
            - x: relative x coordinate of object at pixel (cx,cy) (left-right)
            - y: relative y coordinate of object at pixel (cx,cy) (back-front)
            - z: relative z coordinate (up-down)
        """
        # Get actual depth from stereo vision
        depth = self.frame_processor.get_depth_at_point(cx, cy)/10  # in mm, convert to cm

        # Load camera calibration parameters
        calibration_params = np.load("../stereo_vision/resources/parameters/calibration.npz")
        left_mtx = calibration_params["left_mtx"]

        # Camera intrinsic parameters
        f_x = left_mtx[0, 0]  # Focal length in x
        f_y = left_mtx[1, 1]  # Focal length in y
        p_x = left_mtx[0, 2]  # Principal point x
        p_y = left_mtx[1, 2]  # Principal point y

        # Calculate coordinates in camera frame using pinhole camera model
        # These are the coordinates assuming the camera is at origin pointing forward
        x_cam = (cx - p_x) * (depth / f_x)  # x is left-right
        y_cam = (cy - p_y) * (depth / f_y)  # y is up-down
        z_cam = depth                       # z is forward-backward

        # Camera offset from base (x, y, z)
        camera_offset_x, camera_offset_y, camera_offset_z = (7, 5, 2)

        # Convert to base frame coordinates
        # First rotate based on current angle (rotation around z-axis)
        angle_rad = math.radians(self.current_angle)
        cos_angle = math.cos(angle_rad)
        sin_angle = math.sin(angle_rad)
        
        # Apply rotation around z-axis
        x_rotated = x_cam * cos_angle - z_cam * sin_angle
        z_rotated = x_cam * sin_angle + z_cam * cos_angle
        y_rotated = y_cam  # y doesn't change with rotation around z
        
        # Add camera offset to get coordinates relative to base
        x_base = x_rotated + camera_offset_x
        y_base = y_rotated + camera_offset_y
        z_base = z_rotated + camera_offset_z
        
        # Keep the fixed depth of 25 as requested, but use the calculated x coordinate
        return (x_base, 25, 0)  # left-right, back-front, up-down
    
    def get_scan_position(self, current_angle):
        # Convert angle to radians.
        angle_rad = math.radians(current_angle)
        
        # Calculate x and y on the scanning semi-circle.
        x = self.scanning_radius * math.cos(angle_rad)
        y = self.scanning_radius * math.sin(angle_rad)
        
        return y, x, self.z
    
    def get_optimal_bbox(self, bbox_1, bbox_2, find_smallest=True, comparison="depth") -> tuple:
        # The depth is used to determine optimality.
        value_1 = bbox_1[comparison]
        value_2 = bbox_2[comparison]
        if find_smallest:
            # Return the bounding box with the smallest associated value (bbox[1]).
            if value_1 <= value_2:
                return bbox_1
            else:
                return bbox_2
        else:
            # Return the bounding box with the largest associated value (bbox[1]).
            if value_1 >= value_2:
                return bbox_1
            else:
                return bbox_2

    def compute_inference_bbox(self) -> tuple:
        largest_confidence_bbox = {"midpoint": (), "conf": 0}
        smallest_depth_bbox = {"midpoint": (), "depth": float('inf')}
        smallest_depth_bbox_conf = 0 # Confidence level associated with the smallest depth bounding box.
        
        self.log.debug("Starting compute_inference_bbox")
        # Wait until there is work available and the depth map has been calculated.
        #with self.bbox_condition:
        #    while (self.bbox_buffer.empty() or not self.depth_map):
        #        self.bbox_condition.wait()
        self.log.debug("Depth map available")
        cls = ""

        while not self.bbox_buffer.empty():
            self.log.debug("Processing bbox from buffer")
            with self.bbox_lock:
                box = self.bbox_buffer.get()
            cx, cy = box["midpoint"]  # Centre coordinates of the bounding box.
            cls = box["class"]
            self.log.debug(f"Midpoint: {cx}, {cy}")
            confidence = box["conf"]  # Confidence score.
            self.log.debug(f"Confidence: {confidence}")
            largest_confidence_bbox = self.get_optimal_bbox(
                largest_confidence_bbox, {"midpoint": (cx, cy), "conf": confidence}, False, "conf")
            
            self.log.debug(f"Largest confidence bbox: {largest_confidence_bbox}")
        
            depth = self.frame_processor.get_depth_at_point(cx, cy)
            self.log.debug(f"Depth: {depth}")
            current_smallest = smallest_depth_bbox
            self.log.debug(f"Current smallest: {current_smallest}")
            smallest_depth_bbox = self.get_optimal_bbox(
                smallest_depth_bbox, {"midpoint": (cx, cy), "depth": depth})
            #If the current box is the new smallest, update its associated confidence level.
            if current_smallest != smallest_depth_bbox:
                smallest_depth_bbox_conf = confidence
            self.log.debug(f"Smallest depth box: {smallest_depth_bbox}")

        self.optimal_bbox = smallest_depth_bbox
        self.optimal_bbox["class"] = cls
        self.log.debug(f"Optimal bbox: {self.optimal_bbox}")
        #depth = self.frame_processor.get_depth_at_point(cx, cy)
        #self.optimal_bbox = {"midpoint": (cx, cy), "depth": 30}
        self.log_data['confidence'] = smallest_depth_bbox_conf        
        self.log.debug("Completed compute_inference_bbox")

    def shut_down(self) -> None:
        try:
            self.log.info("Shutting down system")
            self.process_videos = False # Stop processing the video feeds.
            self.stop_video_stream()  # Stop the video streaming
            serial_communication.cleanup_serial(self.serial) # Clean up the robotics communication system.
            # self.frame_processor.release_resources() # Release all stereo vision resources.
            self.log.info("System shutdown complete")
        except Exception as e:
            self.log.error(f"Error when shutting down: {e}", exc_info=True)

    def start_video_stream(self):
        """Start the video streaming thread"""
        print(self.stream_thread is None or not self.stream_thread.is_alive())
        if self.stream_thread is None or not self.stream_thread.is_alive():
            self.stream_enabled = True
            self.stream_thread = Thread(target=self.stream_video_loop)
            self.stream_thread.daemon = True
            self.stream_thread.start()
            self.log.info("Video streaming started at %d FPS", self.stream_fps)
    
    def stop_video_stream(self):
        """Stop the video streaming thread"""
        self.stream_enabled = False
        if self.stream_thread and self.stream_thread.is_alive():
            self.stream_thread.join(timeout=1.0)
            self.log.info("Video streaming stopped")

    def log_collected_litter(self, cls):
        print("Logging collected litter")
        url = f"{self.interface_url}/log_recieve"
        success, encoded_img = cv2.imencode('.jpg', self.frames[0])
        if success:
            img_bytes = encoded_img.tobytes()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
        data = {"type": "litter_collection", "class_label": cls, "image": img_base64, "api_key": self.api_key}
        print(data)
        response = requests.post(url, json=data)
        self.print_response(response)
    
    def stream_video_loop(self):
        """Main loop for streaming video frames to the Django site"""
        while self.stream_enabled:
            current_time = time.time()
            # Check if it's time to send a new frame (1fps)
            if current_time - self.last_frame_time >= 1.0 / self.stream_fps:
                print("Sending frame to server")
                try:
                    frames = self.frames
                    if frames and len(frames) > 0:
                        lf, rf = frames
                        # Get the left frame (or both if needed)
                        left_frame = lf
                        
                        # Convert frame to JPEG
                        success, encoded_img = cv2.imencode('.jpg', left_frame)
                        if success:
                            # Convert to base64 for HTTP transmission
                            img_bytes = encoded_img.tobytes()
                            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
                            
                            # Send to Django server
                            self.send_frame_to_server(img_base64)
                            
                            self.last_frame_time = current_time
                except Exception as e:
                    print(f"Error in video streaming: {e}", exc_info=True)
                    time.sleep(1)  # Prevent rapid error loops
            
            # Sleep to prevent high CPU usage
            time.sleep(0.1)
    
    def send_frame_to_server(self, img_base64):
        """Send a frame to the Django server"""
        try:
            url = f"{self.interface_url}/update_camera_feed"
            payload = {
                "api_key": self.api_key,
                "image": img_base64,
                "camera_id": "left_camera"  # Identify which camera this is
            }
            response = requests.post(url, json=payload, timeout=1.0)
            if response.status_code != 200:
                print(f"Failed to send frame to server: {response.status_code}")
                self.print_response(response)
                self.log.warning(f"Failed to send frame to server: {response.status_code}")
        except requests.RequestException as e:
            self.log.error(f"Error sending frame to server: {e}")


def main():
    print("Running...")

    logging.basicConfig(level=logging.WARNING)  # Default config until args are parsed
    log = logging.getLogger(__name__)
    
    log.info("Starting system")
    manager = SystemManager()
    manager.parse_arguments()
    log.info("Setting up cameras")
    manager.setup_cameras()
    
    log.info("Setting up Pi and Arm communication")
    manager.setup_robotics()

    log.info("Processing video feeds")
    try:
        manager.process_video_feeds()
    except KeyboardInterrupt:
        log.info("Keyboard interrupt received, shutting down")
        manager.shut_down()


if __name__ == "__main__":
    main()
