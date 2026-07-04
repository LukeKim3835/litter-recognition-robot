# Hardware Setup for Stereo Vision with Arducam 8MP IMX219 and Raspberry Pi 4 Model B

## What We Need:

- **Arducam 8MP IMX219 Stereo Camera Bundle**  
  [Amazon Link](https://www.amazon.co.uk/Waveshare-IMX219-83-Stereo-Camera-Binocular/dp/B086JTDG25)

- **Raspberry Pi 4 Model B (4GB)**  
  [Amazon Link](https://www.amazon.co.uk/Raspberry-Pi-Model-4GB/dp/B09TTNF8BT)

- **MicroSD card (32GB or more recommended)**

- **Power Supply for Raspberry Pi**  
  [Amazon Link](https://www.amazon.co.uk/gp/product/B07XBF3P15/ref=ox_sc_act_title_1?smid=A187Y4UVM6ZA0X&psc=1)

- **Camera mount or frame**  
  - 3D printed in the Hack Space (if available)
  
## Setting Up the Hardware

### 1. Setting Up Arducam 8MP IMX219 Stereo Camera Bundle and Raspberry Pi 4 Model B

This is how to set up Arducam 8MP IMX219 Stereo Camera. This camera is easy to set up because its pre-configured for stereo vision. This set up makes it easy to capture stereo images and process them for depth perception.

#### 1.1. Required Hardware:

- Arducam 8MP IMX219 Stereo Camera Bundle
- Raspberry Pi 4 Model B (4GB RAM)
- MicroSD card (32GB or more recommended)
- Power supply (5V 3A)
- Camera mount or frame
- Internet connection (Wi-Fi or Ethernet)

#### 1.2. Installation Steps:

1. **Prepare the Raspberry Pi**:
   - Install Raspberry Pi OS on the MicroSD card, insert it into the Raspberry Pi, and boot the system.
   - Ensure the power supply and internet connection are properly set up.

2. **Connect the Arducam IMX219**:
   - Connect the Arducam Stereo Camera to the CSI port of the Raspberry Pi.
   - The Raspberry Pi 4 supports dual-camera input, so the stereo camera can be connected and function without manual synchronization.

3. **Configure the Camera**:
   - Open the terminal and enable the camera interface on Raspberry Pi by running:
     ```bash
     sudo raspi-config
     ```
   - Go to **Interface Options** and enable the **Camera**. Reboot the system afterward.

4. **Install Arducam Driver and Software**:
   - Download and install the driver and examples for the Arducam camera:
     ```bash
     git clone https://github.com/ArduCAM/MIPI_Camera.git
     cd MIPI_Camera/RPI
     chmod +x ./install_driver.sh
     ./install_driver.sh
     ```

5. **Test the Camera**:
   - Run a test to verify the camera setup:
     ```bash
     python3 arducam_stereo_camera.py
     ```
   - This will ensure the camera is functioning correctly and ready for stereo vision tasks.

#### 1.3. Stereo Vision Configuration:

The Arducam 8MP IMX219 is pre-configured for stereo vision, so you can use **OpenCV** on Raspberry Pi to extract 3D depth data from the stereo images.

- **Install OpenCV**:
  ```bash
  sudo apt update
  sudo apt install python3-opencv

- Stereo Calibration: Use OpenCV to calibrate the stereo cameras for more accurate depth maps by adjusting the images produced by both cameras.

- Generate Depth Map: Utilize OpenCV’s stereoBM or stereoSGBM algorithms to generate depth maps from the stereo images and extract 3D information.

#### 1.4. Project-Specific Setup:

- Optimize Image Processing Speed: If real-time processing is needed, consider lowering the resolution or using multithreading to increase speed.
- Data Transmission: After processing the images, set up a workflow to upload the data to AWS for further analysis. This can be done using AWS SDK or REST APIs from the Raspberry Pi.

#### 2. Additional Considerations:

-	Power Supply: Ensure you have a reliable power source. The Raspberry Pi 4 requires a 5V 3A power supply, especially when powering two cameras simultaneously.
-	Camera Mount: Secure the cameras with a mount or frame to prevent movement during operation. A 3D-printed custom mount may be helpful for stability.
