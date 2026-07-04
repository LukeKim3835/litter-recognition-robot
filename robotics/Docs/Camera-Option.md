# Raspberry Pi Stereo Vision Project Research

Camera options and features for a stereo vision on Raspberry Pi.  Using two cameras to create 3D depth maps and recognize litters.

## Recommended Camera Options

### 1. Raspberry Pi Camera Module 3 (12MP)

- **Pros**:
  - High resolution (12MP) for accurate depth perception and object recognition.
  - Autofocus for clear images at different distances.
  - Affordable (~£20-30).

- **Cons**:
  - Requires manual synchronization for stereo vision.
  - Lower performance in low light.

### 2. Arducam 8MP IMX219 Stereo Camera Bundle

- **Pros**:
  - Pre-configured for stereo vision, no need for manual synchronization.
  - Good balance of resolution (8MP) and performance.
  - Easy to set up with Raspberry Pi.

- **Cons**:
  - Slightly lower resolution than Camera Module 3, which may affect depth accuracy.

### 3. Raspberry Pi High Quality Camera (12.3MP)

- **Pros**:
  - Excellent image quality and interchangeable lenses.
  - High flexibility for custom setups.

- **Cons**:
  - More expensive (~£40-55, lens required).
  - Heavier and bulkier, and more complex to synchronize. 

## Suggested Improvements

### 1. **Camera Synchronization**
- Use hardware triggers or software synchronization to capture frames at the same time.

### 2. **Calibration**
- Use OpenCV to calibrate the cameras for more accurate depth maps.

### 3. **Improved Visualization**
- Apply color mapping to the depth map to make depth information easier to interpret.

### 4. **Better Performance**
- Reduce resolution for real-time processing or use multithreading for faster procesing.

### 5. **Object Detection**
- Integrate machine learning models to recognize liters and track them in 3D space.

## Conclusion

For a balance of cost and performance, the **Raspberry Pi Camera Module 3** is a great choice, but it requires manual synchronization. The **Arducam 8MP Stereo Camera** is easier to set up for stereo vision but has slightly lower resolution. The **Raspberry Pi High Quality Camera** offers the best image quality but is more expensive and harder to configure.

Additional features like synchronization, camera calibration, and improved depth visualization can make the system more accurate and user-friendly.
