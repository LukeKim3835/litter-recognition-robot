#include <Braccio.h>
#include <Servo.h>

Servo base;
Servo shoulder;
Servo elbow;
Servo wrist_rot;
Servo wrist_ver;
Servo gripper;

int cycleCount = 0; // Variable for counting cycles

void setup() {
  // Initialization function and initial position setup for Braccio
  // Set all servo motors to the "safety" position:
  // Base (M1): 90 degrees
  // Shoulder (M2): 45 degrees
  // Elbow (M3): 180 degrees
  // Wrist vertical (M4): 180 degrees
  // Wrist rotation (M5): 90 degrees
  // Gripper (M6): 10 degrees
  Braccio.begin();
}

void loop() {
  if (cycleCount < 2) { // Only operate if cycle count is less than 2
    // First movement
    Braccio.ServoMovement(20, 0, 15, 180, 170, 0, 73);  
    delay(1000); // Wait for 1 second

    // Second movement
    Braccio.ServoMovement(20, 180, 165, 0, 0, 180, 10);  
    delay(1000); // Wait for 1 second

    cycleCount++; // Increment cycle count
  }
  // No further actions once cycle count reaches 2; loop stops
}
