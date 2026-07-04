# 3D-Printed Dual Camera Mount

This document describes a newly designed 3D-printed dual camera mount. It includes an overview of the mount, its measurements, the installation method, and the visual after installation.

## Overview
- **Purpose:** A mount designed to hold cameras on both ends with cables facing upward.
- **Usage:** Attaches to the robot arm's base servo bolt holes with added reinforcement.

https://github.com/user-attachments/assets/7d1375db-25f3-478d-b777-1f8eb591e67a

## Features

- **Form Factor:** Designed for 36 × 36 mm camera boards.
- **Mounting Holes:** Four corner holes matching the camera’s 28.80 mm spacing.
- **Lens Clearance:** Enough space for typical M12 lens mounts (with or without lens hood).
- **Reinforced Support:** Two reinforcing support columns have been integrated between the camera mounting section and the robot arm base mounting area, to counteract the weight of the cameras.
- **Cable Orientation:** Cameras are installed so that the cables face upward.

## Measurements
- **IMX219 Camera Module & Dimensions**:


<img src="https://github.com/user-attachments/assets/422b157d-2c30-4b01-895a-b31150af08b1" alt="IMX219_camera" width="400" /><img src="https://github.com/user-attachments/assets/42586fab-46b8-4e73-a3b9-83a095a2241b" alt="Camera_dimension" width="398" />

- **Dimension Chart**


  | Dimension        | Value        |
  |------------------|-------------:|
  | PCB Width/Height | 36 mm        |
  | Mounting Hole Spacing | 28.80 mm |
  | Hole Diameter    | 3.00 mm      |

  - These dimensions correspond to IMX219.

- **Measurements of robot arm base mounting area**:

<img src="https://github.com/user-attachments/assets/f255236a-1374-4c45-b584-93ef722905e0" alt="IMX219_camera" width="400" height="300"/>
<img src="https://github.com/user-attachments/assets/eec0160d-e6fb-4b01-8170-ac9b9343e13d" alt="IMX219_camera" width="300" height="300"/>

## Assembly Instructions

1. **Print Settings**  
   - **Material:** PLA, PETG, or ABS  
   - **Layer Height:** 0.2 mm (recommended)  
   - **Infill:** 20–30% is sufficient  
   - **Supports:** Not usually needed, depending on your printer’s bridging capability

2. **Attaching the Cameras and Mount**  
   - **Camera Orientation:** Mount the cameras at each end of the mount with the cables facing upward.
   - **Mounting to the Robot Arm:** Align the mount with the bolt holes for the robot arm’s base servo (where the servo is normally attached) and secure it in place.

3. **Reinforced Support Columns**  
   - Due to the weight of the cameras, two support columns have been added between the camera-mounted section and the part of the mount that attaches to the robot arm base.
   - Ensure that these columns are properly aligned and secured during assembly to maintain structural integrity.

4. **Attaching the Camera Module**  
   - Align the camera’s four corner holes with the mount’s corresponding holes.  
   - Insert M2 or M3 screws through the camera and into the mount.  
   - Secure the screws with nuts on the opposite side.

5. **Cable Management**
   - Optionally, use zip ties or cable clips to keep the cable in place.

6. **Visual after installation**
   - It should look like below when its assembled(I can't find exact camera model, so the mounting hole spacing is not accurate for this video.):


https://github.com/user-attachments/assets/4f456cc6-36da-432e-a356-d03c07a7aa74

## Reference

- [Autodesk Fusion 360](https://www.autodesk.com/products/fusion-360/personal)
- [Tinkercad](https://www.tinkercad.com)
- [IMX219 Camera Module Specifications](https://thepihut.com/products/8mp-sony-imx219-camera-module-with-m12-lens-for-raspberry-pi?variant=39626873012419&country=GB&currency=GBP&utm_medium=product_sync&utm_source=google&utm_content=sag_organic&utm_campaign=sag_organic&gad_source=1&gclid=CjwKCAjwvr--BhB5EiwAd5YbXqBM5ZtmtrUTyPxcINnjv1o8oGOp-1-4V0qGYoxZGi5rBKu1pxo3-xoCrnwQAvD_BwE)
- [IMX219 Camera Module Dimensions](https://uk.robotshop.com/products/arducam-8mp-sony-imx219-camera-module-cs-lens-2718-raspberry-pi)
