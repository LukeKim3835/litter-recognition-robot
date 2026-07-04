# Standard
import argparse
import threading
from queue import Queue

# Third-Party
import numpy as np
import matplotlib as plt
import math

# Local
from litter_analysis import main as la_main
from robotics.robot_arm.src.raspberry_pi import main_control as robotics_mc, servo_control as robotics_sc, auto_pick_up as robotics_ap
from stereo_vision.src import stereo_main


class SystemManager:
    def __init__(self, pt_path="../litter_analysis/yolo_taco_model.pt"):
        self.cnn_model = la_main.TacoPredictor(pt_path)
        self.frame_processor = stereo_main.SingleFrameProcessor(0)
        self.frame_processor.calibrate_single_camera()
        self.args = []
        self.process_videos = True

        self.direction = "right"
        self.radius = 12
        self.current_angle = 90

        # Shared variables with a lock.
        self.frames = ()
        self.depth_map = None
        self.bbox_buffer = Queue()
        self.bbox_lock = threading.Lock()
        self.bbox_condition = threading.Condition(self.bbox_lock)
        self.optimal_bbox = ()

        self.lock = threading.Lock()

    def parse_arguments(self) -> argparse.Namespace:
        parser = argparse.ArgumentParser(description="Run inference on input images.")
        parser.add_argument("--output_dir", default="../data/runs/detect/exp", help="Directory to save results")
        parser.add_argument("--recalibrate", action='store_true', help="Trigger camera recalibration")
        parser.add_argument("--show-calibration-score", action='store_true', help="Toggle display calibration score")
        parser.add_argument("--visualise-maps", action='store_true', help="Toggle visualisation of maps")
        self.args = parser.parse_args()
        return self.args

    def setup_cameras(self) -> None:
        self.frame_processor.setup_cameras()

    def setup_robotics(self):
        serial = robotics_sc.initialize_serial()
        if serial:
            self.serial = serial


    # def compute_depth_map(self):
    #     if len(self.frames) > 0:
    #         temp_map = self.frame_processor.compute_depth_map(visualise_map=self.args.visualise_maps)
    #         with self.lock:
    #             self.depth_map = temp_map
    #             with self.bbox_lock:
    #                 # In case this is reached after the buffer has been filled, the robotics thread needs to be woken up.
    #                 self.bbox_condition.notify()

    def run_inference(self):
        if self.frame:
            boxes = self.cnn_model.predict(self.frame)
            with self.bbox_lock:
                # Enqueue all of the boxes to the buffer.
                [self.bbox_buffer.put(box) for box in boxes]


    def robotics_task(self):
        self.compute_inference_bbox()
        if len(self.bbox_buffer) > 0:
            if not self.optimal_bbox:
                print("Optimal bounding box not found.")
                return 
            
            # Focal Length (in pixels)
            f_x = self.frame_processor.mtx[0, 0]
            f_y = self.frame_processor.mtx[1, 1]

            # Principal Point (in pixels)
            c_x = self.frame_processor.mtx[0, 2]
            c_y = self.frame_processor.mtx[1, 2]

            x_cm = (self.optimal_bbox["midpoint"][0] - c_x) * (self.radius / f_x)
            x_offset = 7.5
            litter_x = x_cm - x_offset

            angle = math.asin(litter_x / self.radius)
            self.current_angle += angle
            robotics_sc.move_arm_by_angle(self.serial, angle)

            robotics_ap.pick_up_litter(self.current_angle)
            robotics_ap.deposit_litter()

            robotics_sc.move_arm_return(self.serial)
        else:
            robotics_sc.move_arm_by_angle(self.serial, 10)
        


    def process_frame(self):
        # Capture the frames synchronously first.
        self.frame_processor.read_camera()
        self.frame = self.frame_processor.get_frame()
        if not self.frame:
            raise ValueError("Failed to retrieve frame.")

        self.run_inference()
        self.robotics_task()


    def process_video_feeds(self):
        # Main processing loop.
        while self.process_videos:
            try:
                self.process_frame()
                with self.bbox_lock:
                    self.manager.bbox_buffer = Queue() # Reset the queue.
            except Exception as e:
                print(f"Error during video feed processing: {e}")
                break


    def show_box(self, bbox):
         _, ax = plt.subplots(1, 1, figsize=(12, 8))
         ax.imshow()
         ax.plot(bbox.midpoint[0], bbox.midpoint[1], 'rx', markersize=10, label='Midpoint')
         ax.set_title("Litter Detection")
         ax.axis("off")
         plt.show()

    def get_3d_coordinates(self, cx, cy) -> tuple[np.float32, np.float32, np.float32]:
        point = self.frame_processor.get_3D_point(cx, cy)
        X, Y, Z = point
        return X, Y, Z
    
    def get_optimal_bbox(self, bbox_1, bbox_2, find_right_most=True) -> tuple:
        if find_right_most:
            # Return the bounding box with the smallest associated value (bbox[1]).
            if bbox_1["midpoint"][0] > bbox_2["midpoint"][0]:
                return bbox_1
            else:
                return bbox_2
        else:
            # Return the bounding box with the largest associated value (bbox[1]).
            if bbox_1["midpoint"][0] <= bbox_2["midpoint"][0]:
                return bbox_1
            else:
                return bbox_2

    def compute_inference_bbox(self) -> tuple:
        left_most_bbox = {"midpoint": (0.0, 0.0)}
        right_most_bbox = {"midpoint": (1.0, 1.0)}

        while not self.bbox_buffer.empty():
            with self.bbox_buffer:
                box = self.bbox_buffer.get()
            cx, cy = box.midpoint  # Centre coordinates of the bounding box.
            confidence = box.conf  # Confidence score.
            if self.direction == "right":
                left_most_bbox = self.get_optimal_bbox(
                    left_most_bbox, {"midpoint": (cx, cy), "conf": confidence}, False)
                self.optimal_bbox = left_most_bbox
            else:
                right_most_bbox = self.get_optimal_bbox(
                    right_most_bbox, {"midpoint": (cx, cy), "conf": confidence})
                self.optimal_bbox = right_most_bbox

    
    def shut_down(self) -> None:
        try:
            self.process_videos = False # Stop processing the video feeds.
            robotics_sc.cleanup_serial(self.serial) # Clean up the robotics communication system.
            self.frame_processor.release_resources() # Release all stereo vision resources.
            # TODO: Shut down deep learning cleanly (if needed).
        except Exception as e:
            print("Error when shutting down.")


def main():
    print("Running...")
    manager = SystemManager()
    
    manager.parse_arguments()

    print("Setting up cameras.")
    manager.setup_cameras()

    print("Setting up robotics.") 
    manager.setup_robotics()

    print("Processing video feeds.")
    try:
        manager.process_video_feeds()
    except KeyboardInterrupt:
        # Shut everything down cleanly.
        manager.shut_down()


if __name__ == "__main__":
    main()