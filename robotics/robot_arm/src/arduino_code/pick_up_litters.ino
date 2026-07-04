#include <Braccio.h>
#include <Servo.h>

Servo base;
Servo shoulder;
Servo elbow;
Servo wrist_rot;
Servo wrist_ver;
Servo gripper;

int baseAngle = 90;
int shoulderAngle = 90;
int elbowAngle = 90;
int wristVerticalAngle = 90;
int wristRotationAngle = 90;
int gripperAngle = 10;

String currentAngle = "";
int prevAngle = 0;
int totalAngle = 90

void setup() {
  Braccio.begin();
  Serial.begin(9600);

  
  base.attach(11);
  shoulder.attach(10);
  elbow.attach(9);
  wrist_ver.attach(6);
  wrist_rot.attach(5);
  gripper.attach(3);

  
  base.write(baseAngle);
  shoulder.write(shoulderAngle);
  elbow.write(elbowAngle);
  wrist_ver.write(wristVerticalAngle);
  wrist_rot.write(wristRotationAngle);
  gripper.write(gripperAngle);
}


void handle_movement(command) {
  switch (command) {
    case 'r':
      int newTotal = totalAngle - prevAngle;
      if ((newTotal) >= 0 && (newTotal <= 180)) {
        base.write(-prevAngle);
        totalAngle = newTotal;
      }
    case 'q':
      int newAngle;
      if (isDigit(currentAngle[0])) {
        int newAngle = currentAngle.toInt();
        newAngle = constrain(currentAngle, 0, 90);
      } else if (currentAngle[0] == "-") {
        char* newAngle = &currentAngle[1];
        newAngle = newAngle.toInt() * -1;
        newAngle = constrain(newAngle, -90, 0)
      } else {
        return;
      }
      int newTotal = totalAngle + newAngle;
      if ((newTotal) >= 0 && (newTotal <= 180)) {
        totalAngle = newTotal;
        base.write(newAngle);
        prevAngle = newAngle;
        currentAngle = "";
      }
    else:
      currentAngle += command;
  }
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();

    // handle_manual_control(command)
    handle_movement(command);
  }
}


void handle_manual_control(command) {
  switch (command) {
    case 'w': 
      shoulderAngle = constrain(shoulderAngle - 15, 0, 180);
      shoulder.write(shoulderAngle);
      break;
    case 's': 
      shoulderAngle = constrain(shoulderAngle + 30, 0, 180);
      shoulder.write(shoulderAngle);
      break;
    case 'q':
      elbowAngle = constrain(elbowAngle + 80, 0, 180);
      elbow.write(elbowAngle);
      break;
    case 'e':
      elbowAngle = constrain(elbowAngle - 80, 0, 180);
      elbow.write(elbowAngle);
      break;
    case 'o': 
      gripperAngle = constrain(gripperAngle + 130, 10, 73);
      gripper.write(gripperAngle);
      break;
    case 'c': 
      gripperAngle = constrain(gripperAngle - 130, 10, 73);
      gripper.write(gripperAngle);
      break;
    case 'r': 
      baseAngle = 90;
      shoulderAngle = 90;
      elbowAngle = 90;
      wristVerticalAngle = 90;
      wristRotationAngle = 90;
      gripperAngle = 10;

      base.write(baseAngle);
      shoulder.write(shoulderAngle);
      elbow.write(elbowAngle);
      wrist_ver.write(wristVerticalAngle);
      wrist_rot.write(wristRotationAngle);
      gripper.write(gripperAngle);
      break;
  }
}