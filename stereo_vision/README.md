# Stereo Vision Documentation 
## Overview 
**Goal**: The aim of the stereo vision section of this project is to use a dual camera setup to triangulate and obtain 3D world coordinates, which can then be used to manuveur the robotic arm correctly. 

## Dependencies 
### Libraries
- [**OpenCv**](https://opencv.org): primarily used to compute and setup all the necessary parameters and conditions to project the camera vision in 3D coordinate space
- [**Numpy**](https://numpy.org/): used to send and receive image data very efficently in matrix form
- [**Natsort**](https://pypi.org/project/natsort/): provided a natural ordering when sorting images 
### Installation 
All necessary libraries can be installed via the requirements.txt file in the root of the directory via this command:
```bash
pip install -r requirements.txt
```

## Structure
The main body of the stereo vision code is comprised of:
- [**Image Acquisition**](#Image-Acquisition)
- [**Calibration**](#Calibration)
- [**Rectification**](#Rectification)
- [**Reprojection**](#Reprojection)

Visual representation of directory structure:
```plaintext
├── stereo_vision/     
│   ├── __init__.py
|   ├── resources
|       └── Parameters
|           └── calibration.npz  
│   └── src
|       ├── calibration.py
|       ├── rectification.py
|       ├── stereo_main.py
|       ├── stereo_setup.py
|       ├── image_save.py
|       └── constants.py 
```

## Image Acquisition
The Image Acquisition stage requires the user to take a **minimum of 20** images of a **chessboard pattern** (internal dimensions must be known) on both the left and right camera of the stereo vision pair. 
Images can be captured very quickly

### Process:
1. Run ```image_save.py``` using one of these commands:
  
- To ensure all previous images have been removed for a clean start use
```bash
python --clear image_save.py
```
- To start image numbering from integer n use
```bash
python --start n image_save.py
```
2. Press 's' key on the keyboard to capture an image simultaneously on both the left and right camera

3. Once done capturing press 'q' key on the keyboard to close program 

## Calibration
The calibration stage calibrates the stereo cameras against the images captured during the Image Acquisition stage. The greater the number of images captured the better the result of the calibration stage

### Process:
1. Path to both left and right images are passed to a camera_calibration function which will calibrate each camera one at a time and produce calibration parameters for each
   
2. Once singular calibration is done on both cameras, camera matrices can be further refined by OpenCv's **getOptimalNewCameraMatrix()** method like such:
   ```Python
   self.left_mtx, _ = cv2.getOptimalNewCameraMatrix(self.left_mtx, ...)
   self.right_mtx, _ = cv2.getOptimalNewCameraMatrix(self.right_mtx, ...)
   ```
   
3. Stereo calibration is now performed on both camera parameters to provide us with new parameters that have been **calibrated against each other rather than singularly**. That would look something like this:
   ```Python
   self.retval, self.left_mtx, self.left_dist, self.right_mtx, self.right_dist, self.R, self.T, self.E, self.F = cv2.stereoCalibrate(self.left_objpoints, ...) 
   ```

4. Quality of calibration can then be assessed via the **show_stereo_calibration_score()** method for both cameras and **show_individual_calibration_score()** one for individual cameras

### Result 
As a result of valid calibration of cameras you should obtain calibration parameters to relate both cameras together. These parameters will be stored in the ```calibration.npz``` file shown above.

If calibration is working correctly chessboard pattern within the images will be marked like this: 
<img src="https://raw.githubusercontent.com/MarkHedleyJones/markhedleyjones.github.io/master/media/calibration-checkerboard-collection/calibration-checkerboard-collection.svg" alt="Alt text" width="1000" height="500">

## Rectification
The recification stage makes use of the calibration parameters by the calibration stage to rectifiy/undistort an image. The key idea is to ensure both cameras are aligned, allowing easier computation of depth

### Process
1. **camera_rectification()** is called with the required parameters. This method will internally call OpenCv's **cv2.initUndistortRectifyMap()** method to set up rectify maps for both cameras. The method gets called like this:
   ```Python
   self.camera_rectification(left_mtx, left_dist, right_mtx, right_dist, R, T, image_size)
   ```
   - **Note**: As a result of of this function call the reprojection matrix **Q** is also constructed
2. each frame can be rectified one at a time using the **rectify_frame()** method like such:
   ```Python
   rectified_left_frame = cv2.remap(left_frame, self.left_map_x, self.left_map_y, cv2.INTER_LANCZOS4)
   rectified_right_frame = cv2.remap(right_frame, self.right_map_x, self.right_map_y, cv2.INTER_LANCZOS4)
   ```

### Result
As a result of rectifying frames, you will now have 2 camera feeds which both are undistorted and align with each other. This will be necessary when constructing the disparity/depth map.

An example of correct and accurate rectification of frames would look something like this:

<p align="center">
  <img src="https://blog.ampedsoftware.com/wp-content/uploads/2023/11/image8-2.jpg" alt="" width="600" height="300">
</p>


## Reprojection
The final reprojection stage requires projecting a disparity map into 3D coordinates, allowing you to have access to a depth value for any given pixel in the frame

### Process
**In** ```stereo_main.py```:
  1. A disparity map can be computed from the left and the right frame via the function call **compute_depth_map()**. This function first converts images to grayscale and then uses OpenCv's **Semi-Global Block Matching (SGBM)** algorithm to construct the disparity map
  2. Disparity map is then passed onto the depth module to convert into 3D coordinates
  3. Depth can be then extracted from the depth module 

**In** ```depth.py```:
  1. A 3D projection of the disparity is formed by the function call **init_3D_points_map()**. Function usage would look like this:
  ```Python
  self.init_3D_points_map(disparity)
  ```  
  2. Depth can be returned in 3 ways:
     - at a **point**
       ```Python
       depth = self.get_depth_at_point(cx, cy)
       ```
     - at a **region**
       ```Python
       depth = self.get_depth_at_region(cx, cy, w, h)
       ```
     - via **3D coordianates**
       ```Python
       X, Y, Z = self.get_3D_point(cx, cy)
       depth = Z
       ```  

### Result
As a result, we obtain either the depth at a point/region directly or a way to have access to the 3D coordinates of a given point in a disparity map. This can then be converted into movement commands for the robotic arm, allowing navigation to the target point

## Possible Improvements
- **Noise Reduction**: Apply techniques like Gaussian or median filtering to reduce image noise, enabling more accurate depth computation.
- **Neural Network Integration**: Utilize trained neural networks for estimating depth directly from stereo images, potentially improving accuracy in complex scenes.
- **Multi-Camera Setup**: Incorporate more than two cameras to capture additional viewpoints, enhancing depth information and robustness in challenging scenarios.
- **Parallel Processing**: Optimize computations using parallel processing techniques to significantly reduce total computation time and improve real-time performance.
  

## References
1. **[OpenCV Documentation](https://docs.opencv.org)**  
   **Notes:** Official documentation for OpenCV, used for understanding all necessary functions related to stereo vision.

2. **[How to do Stereo Vision and Depth Estimation with OpenCV C++ and Python](https://www.youtube.com/watch?v=KOSS24P3_fY&list=PLCpB2LmtGbuel31gdKHSV_HBaZa2guc6Y)**  
   **Notes:** Youtube video describing the theory/process behind stereo vision.

3. **[Depth Estimation with OpenCV Python for 3D Object Detection](https://www.youtube.com/watch?v=uKDAVcSaNZA&list=PLCpB2LmtGbuel31gdKHSV_HBaZa2guc6Y&index=4)**  
   **Notes:** Youtube video showing step by step the general python code structure to implement stereo vision.

4. **[Calculating a depth map from a stereo camera with OpenCV](https://albertarmea.com/post/opencv-stereo-camera/)**  
   **Notes:** Article explaining the process of stereo vision whilst debugging common occuring errors that may happen during each stage.
