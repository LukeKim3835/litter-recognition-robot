#include <Braccio.h>
#include <Servo.h>
#include <Arduino.h>
#include <math.h>

Servo base;
Servo shoulder;
Servo elbow;
Servo wrist_ver;
Servo wrist_rot;
Servo gripper;

#define MOVEMENT_SPEED 10

// Robot Parameters
const float SHOULDER_OFFSET = 3;
const float L1 = 12.8;
const float L2 = 12.5;
const float L3 = 18.5;

const int BASE_MIN_ANGLE     = 0;
const int BASE_MAX_ANGLE     = 180;
const int SHOULDER_MIN_ANGLE = 0;
const int SHOULDER_MAX_ANGLE = 180;
const int ELBOW_MIN_ANGLE    = 0;
const int ELBOW_MAX_ANGLE    = 180;
const int WRIST_MIN_ANGLE    = 0;
const int WRIST_MAX_ANGLE    = 180;




// Forward declarations.
void processCommand(const String &command);
void executeMoveCommand(const String &command);
void executeGripCommand(const String &command);
bool parseMoveCommand(const String &cmd, float &x, float &y, float &z);
bool solveIK(float x, float y, float z,
             int &baseAngle, int &shoulderAngle, int &elbowAngle, int &wristAngle);



void setup() {
    Serial.begin(115200);
    Braccio.begin();
    delay(1000);
    base.write(0);
    delay(1000);
}


void loop() {
    if (Serial.available() > 0) {
      String command = Serial.readStringUntil('\n');
      command.trim();
      if (command.length() > 0) {
        processCommand(command);
      }
    }
}


bool parseBaseRotationCommand(const String &command, float &angle){
  int idx = command.indexOf(' ');
  if (idx < 0) return false;
  String rest = command.substring(idx + 1);
  rest.trim();
  angle = rest.toFloat();
  return true;
}

void executeBaseRotationCommand(const String &command){
  float angle = 0;
  int delay_time = 200;
  if(parseBaseRotationCommand(command, angle)){
    angle = constrain(angle, 0, 180);
    int currentAngle = base.read();
    int steps = abs(angle - currentAngle) / 10;
    int stepSize = (angle - currentAngle) / steps;
    for(int i = 1; i <= steps; i++){
      base.write(currentAngle + stepSize * i);
      delay(delay_time);
    }
    Serial.println("OK");
  }
}



void processCommand(const String &command) {
    if (command.startsWith("MOVE")) {
      executeMoveCommand(command);
    } else if (command.startsWith("GRIP")) {
      executeGripCommand(command);
    } else if(command.startsWith("ROTATE")){
        executeRotateCommand(command);
    } else if(command.startsWith("ANGLES")){
      executeAnglesCommand(command);
    } else if(command.startsWith("BASE")){
      executeBaseRotationCommand(command);
    }
    else {
      Serial.println("Unknown command");
    }
}

void executeRotateCommand(const String &command){
    int spaceIndex = command.indexOf(' ');
    if (spaceIndex > 0) {
      String angleStr = command.substring(spaceIndex + 1);
      int angleValue = angleStr.toInt();
      angleValue = constrain(angleValue, 0, 180);
      base.write(angleValue);
      Serial.println("OK");
    } else {
      Serial.println("Invalid ROTATE command format");
    }
    Serial.println("OK");
}

void executeAnglesCommand(const String &command){
  float baseAngle = 0, shoulderAngle = 0, elbowAngle = 0, wristAngle = 0;
  if(parseAnglesCommand(command, baseAngle, shoulderAngle, elbowAngle, wristAngle)){
    // Clamp computed angles.
    baseAngle     = constrain(baseAngle, BASE_MIN_ANGLE, BASE_MAX_ANGLE);
    shoulderAngle = constrain(shoulderAngle, SHOULDER_MIN_ANGLE, SHOULDER_MAX_ANGLE);
    elbowAngle    = constrain(elbowAngle, ELBOW_MIN_ANGLE, ELBOW_MAX_ANGLE);
    wristAngle    = constrain(wristAngle, WRIST_MIN_ANGLE, WRIST_MAX_ANGLE);

    Serial.print("Moving to => base=");
    Serial.print(baseAngle);
    Serial.print(", shoulder=");
    Serial.print(shoulderAngle);
    Serial.print(", elbow=");
    Serial.print(elbowAngle);
    Serial.print(", wrist_ver=");
    Serial.println(wristAngle);

    // Move the robotic arm.
    //base.write(baseAngle);
    Braccio.ServoMovement(MOVEMENT_SPEED,
                          baseAngle,
                          shoulderAngle,
                          elbowAngle,
                          wristAngle,  // wrist_ver
                          90,          // wrist_rot (default)
                          10);         // gripper (default open position)
    Serial.println("OK");
  }else {
    Serial.println("Failed to parse MOVE command");
  }
}
  
void executeMoveCommand(const String &command) {
    float x = 0, y = 0, z = 0;
    if (parseMoveCommand(command, x, y, z)) {
      Serial.print("Parsed target => X=");
      Serial.print(x, 2);
      Serial.print(" Y=");
      Serial.print(y, 2);
      Serial.print(" Z=");
      Serial.println(z, 2);
  
      int baseAngle = 90, shoulderAngle = 90, elbowAngle = 90, wristAngle = 90;
      if (solveIK(x, y, z, baseAngle, shoulderAngle, elbowAngle, wristAngle)) {
        // Clamp computed angles.
        baseAngle     = constrain(baseAngle, BASE_MIN_ANGLE, BASE_MAX_ANGLE);
        shoulderAngle = constrain(shoulderAngle, SHOULDER_MIN_ANGLE, SHOULDER_MAX_ANGLE);
        elbowAngle    = constrain(elbowAngle, ELBOW_MIN_ANGLE, ELBOW_MAX_ANGLE);
        wristAngle    = constrain(wristAngle, WRIST_MIN_ANGLE, WRIST_MAX_ANGLE);
  
        Serial.print("Moving to => base=");
        Serial.print(baseAngle);
        Serial.print(", shoulder=");
        Serial.print(shoulderAngle);
        Serial.print(", elbow=");
        Serial.print(elbowAngle);
        Serial.print(", wrist_ver=");
        Serial.println(wristAngle);
  
        // Move the robotic arm.
        Braccio.ServoMovement(MOVEMENT_SPEED,
                              baseAngle,
                              shoulderAngle,
                              elbowAngle,
                              wristAngle,  // wrist_ver
                              90,          // wrist_rot (default)
                              10);         // gripper (default open position)
        Serial.println("OK");
      } else {
        Serial.println("Target out of range or invalid IK solution!");
      }
    } else {
      Serial.println("Failed to parse MOVE command");
    }
}
  
void executeGripCommand(const String &command) {
    int spaceIndex = command.indexOf(' ');
    if (spaceIndex > 0) {
      String angleStr = command.substring(spaceIndex + 1);
      int angleValue = angleStr.toInt();
      angleValue = constrain(angleValue, 10, 73);
      gripper.write(angleValue);
      Serial.print("Gripper angle set to: ");
      Serial.println(angleValue);
    } else {
      Serial.println("Invalid GRIP command format");
    }
    Serial.println("OK");
}
  
// parseMoveCommand() extracts three float values (x, y, z)
// from a command string of the form "MOVE x y z".
bool parseMoveCommand(const String &cmd, float &x, float &y, float &z) {
    int idx = cmd.indexOf(' ');
    if (idx < 0) return false;
    String rest = cmd.substring(idx + 1);
    rest.trim();
    int idx1 = rest.indexOf(' ');
    if (idx1 < 0) return false;
    int idx2 = rest.indexOf(' ', idx1 + 1);
    if (idx2 < 0) return false;
    String sx = rest.substring(0, idx1);
    String sy = rest.substring(idx1 + 1, idx2);
    String sz = rest.substring(idx2 + 1);
    x = sx.toFloat();
    y = sy.toFloat();
    z = sz.toFloat();
    return true;
  }


  bool parseAnglesCommand(const String &cmd, float &base_angle, float &shoulder_angle, float &elbow_angle, float &wrist_angle) {
    int idx = cmd.indexOf(' ');
    if (idx < 0) return false;
    String rest = cmd.substring(idx + 1);
    rest.trim();
    int idx1 = rest.indexOf(' ');
    if (idx1 < 0) return false;
    int idx2 = rest.indexOf(' ', idx1 + 1);
    if (idx2 < 0) return false;
    int idx3 = rest.indexOf(' ',idx2 + 1);
    String sx = rest.substring(0, idx1);
    String sy = rest.substring(idx1 + 1, idx2);
    String sz = rest.substring(idx2 + 1, idx3);
    String sf = rest.substring(idx3 + 1);
    base_angle = sx.toFloat();
    shoulder_angle = sy.toFloat();
    elbow_angle = sz.toFloat();
    wrist_angle = sf.toFloat();
    return true;
  }
  
  // solveIK() computes the inverse kinematics for the 3-link arm.
  // Returns true if a valid solution is found, false otherwise.
  // The computed angles are provided via reference parameters.
  bool solveIK(float x, float y, float z,
               int &baseAngle, int &shoulderAngle, int &elbowAngle, int &wristAngle) {
    // 1. Compute base angle from target (x, y)
    float baseRad = atan2(y, x);
    float baseDeg = degrees(baseRad);
    float baseDegAdj = 90.0 - baseDeg; 
  
    // 2. Compute horizontal distance and adjust vertical coordinate.
    float R = sqrt(x * x + y * y);
    float Zs = z - SHOULDER_OFFSET;
    float distTarget = sqrt(R * R + Zs * Zs);
    float dist2Link = distTarget - L3;
    if (dist2Link < 0) {
      return false;
    }
    float maxReach = L1 + L2;
    if (dist2Link > maxReach) {
      return false;
    }
  
    // 3. Compute inverse kinematics for shoulder and elbow (2-link IK).
    float d = dist2Link;
    float num = (d * d - L1 * L1 - L2 * L2) / (2.0 * L1 * L2);
    if (num < -1.0 || num > 1.0) {
      return false;
    }
    float theta2 = acos(num);
    float elbowRad = PI - theta2;
    float elbowDeg = degrees(elbowRad);
  
    float alpha = atan2(Zs, (dist2Link > 0 ? dist2Link : 0.0001));
    float cosBeta = (L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d);
    if (cosBeta < -1.0 || cosBeta > 1.0) {
      return false;
    }
    float beta = acos(cosBeta);
    float shoulderRad = alpha + beta;
    float shoulderDeg = degrees(shoulderRad);
  
    // 4. Compute wrist angle to keep the gripper horizontal.
    float wristVerDeg = -(shoulderDeg + elbowDeg);
  
    // 5. Assign final angles (rounded).
    baseAngle = (int)(baseDegAdj + 0.5);
    shoulderAngle = (int)(shoulderDeg + 0.5);
    elbowAngle = (int)(elbowDeg + 0.5);
    wristAngle = (int)(wristVerDeg + 0.5);
  
    return true;
}