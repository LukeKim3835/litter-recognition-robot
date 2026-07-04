/*******************************************************
 * Braccio + Inverse Kinematics (IK) Example Code
 *
 * 1) Parsing the "MOVE X Y Z" command string
 *******************************************************/

#include <Braccio.h>
#include <Servo.h>

Servo base;
Servo shoulder;
Servo elbow;
Servo wrist_ver;
Servo wrist_rot;
Servo gripper;


#define MOVEMENT_SPEED  10


const float SHOULDER_OFFSET = 3;  
const float L1 = 12.8;            
const float L2 = 12.5;            
const float L3 = 18.5;             


const int BASE_MIN_ANGLE     = 0;
const int BASE_MAX_ANGLE     = 180;
const int SHOULDER_MIN_ANGLE = 15;
const int SHOULDER_MAX_ANGLE = 165;
const int ELBOW_MIN_ANGLE    = 0;
const int ELBOW_MAX_ANGLE    = 180;
const int WRIST_MIN_ANGLE    = 0;
const int WRIST_MAX_ANGLE    = 180;


bool parseMoveCommand(const String &cmd, float &x, float &y, float &z);
bool solveIK(float x, float y, float z,
             int &baseAngle, int &shoulderAngle, int &elbowAngle, int &wristAngle);
void setup() {
  Serial.begin(115200);

  // SOFT_START
  Braccio.begin();

}

void loop() {
  
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command.startsWith("MOVE")) {
      // "MOVE 15 10 8"
      float x = 0, y = 0, z = 0;
      if (parseMoveCommand(command, x, y, z)) {
        Serial.print("Parsed target => X=");
        Serial.print(x, 2);
        Serial.print(" Y=");
        Serial.print(y, 2);
        Serial.print(" Z=");
        Serial.println(z, 2);

        // IK calculate
        int baseAngle = 90;
        int shoulderAngle = 90;
        int elbowAngle = 90;
        int wristAngle = 90;

        bool ok = solveIK(x, y, z,
                          baseAngle, shoulderAngle, elbowAngle, wristAngle);

        if (!ok) {
          Serial.println("Target out of range or invalid IK solution!");
        } else {
          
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

          // robot move
          Braccio.ServoMovement(MOVEMENT_SPEED,
                                baseAngle,
                                shoulderAngle,
                                elbowAngle,
                                wristAngle,  // wrist_ver
                                90,          // wrist_rot 
                                10);         // gripper
          Serial.println("OK");
        }
      }
        else if (command.startsWith("GRIP")) {
          // "GRIP angle" 
          int spaceIndex = command.indexOf(' ');
          if (spaceIndex > 0) {
            String angleStr = command.substring(spaceIndex + 1);
            int angleValue = angleStr.toInt();
        
        // 
            angleValue = constrain(angleValue, 10, 73);

        // 
            gripper.write(angleValue);

        // 
            Serial.print("Gripper angle set to: ");
            Serial.println(angleValue);
        }
        Serial.println("OK");
      }
    }
  }
}

bool parseMoveCommand(const String &cmd, float &x, float &y, float &z);
 {
  // Parse the three numbers following "MOVE"
  int idx = cmd.indexOf(' ');
  if (idx < 0) return false;
  String rest = cmd.substring(idx + 1);
  rest.trim();

  // Split by spaces (a simple split)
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

/*******************************************************
 * 2) solveIK: (X, Y, Z) -> (baseAngle, shoulderAngle, elbowAngle, wristVerAngle)
 *    - Measurements are in centimeters
 *    - The base rotates in the XY plane.
 *    - The shoulder and elbow are assumed to be in a 2-link planar mechanism.
 *    - The wristVer is computed simply as "keeping horizontal" 
 *      or as an extension of the arm.
 *******************************************************/
bool solveIK(float x, float y, float z,
             int &baseAngle, int &shoulderAngle, int &elbowAngle, int &wristAngle)
{
  // 1) baseAngle: Compute the angle of the target (x,y) in the XY plane
  float baseRad = atan2(y, x); // Range: -pi to pi
  float baseDeg = degrees(baseRad);
  // Convert based on Braccio’s convention (0 to 180): assuming 90° faces the positive X-axis.
  // If 0° is the front and positive angles turn to the left, adjust accordingly.
  // Here, to have 90° for x>0, y=0:
  float baseDegAdj = 90.0 - baseDeg;

  // 2) Adjust the horizontal distance and vertical coordinate.
  // Since the shoulder joint is 6.5 cm above the base,
  // use (Z - SHOULDER_OFFSET) relative to the shoulder.
  float R = sqrt(x * x + y * y); // Horizontal distance from the base to the target
  float Zs = z - SHOULDER_OFFSET;

  // The end-effector (gripper tip) must reach the target, but
  // the actual "arm" (from Shoulder through Elbow to Wrist) is handled by L1 and L2,
  // while the final L3 ("Wrist to Tip") is subtracted (i.e., the 2-link system must reach a point L3 closer).
  float distTarget = sqrt(R * R + Zs * Zs);
  
  // Assuming the wrist is in line with the arm,
  // the effective 2-link target distance = distTarget - L3.
  // (If distTarget < L3, it's unreachable; if distTarget > L1+L2+L3, it's also unreachable.)
  float dist2Link = distTarget - L3;
  if (dist2Link < 0) {
    // The gripper is too close to the shoulder -> unreachable
    return false;
  }

  // 3) Perform 2D inverse kinematics on the 2-link system (lengths L1 and L2)
  // If L1 + L2 < dist2Link, then full extension is not possible -> unreachable
  float maxReach = L1 + L2;
  if (dist2Link > maxReach) {
    // Too far to reach
    return false;
  }

  // In the shoulder-elbow plane:
  // Compute the elbow angle (θ2) and the shoulder angle (θ1)
  // Standard 2-link IK:
  //   cosθ2 = (d^2 - L1^2 - L2^2) / (2 * L1 * L2)
  //   θ2 = π - arccos(...)
  //   θ1 = α + β, where
  //     α = atan2(Zs, R')    (R' is approximately dist2Link)
  //     β = arccos((L1^2 + d^2 - L2^2) / (2 * L1 * d))
  float d = dist2Link;  
  float num = (d * d - L1 * L1 - L2 * L2) / (2.0f * L1 * L2);
  if (num < -1.0f || num > 1.0f) {
    return false; // Consider floating point errors
  }
  float theta2 = acos(num);
  // Typically, for an "upward-bent" elbow, set elbow angle = π - theta2
  float elbowRad = PI - theta2;
  float elbowDeg = degrees(elbowRad);

  // For the shoulder:
  float alpha = atan2(Zs, (dist2Link > 0.0f ? dist2Link : 0.0001f));
  float cosBeta = (L1 * L1 + d * d - L2 * L2) / (2.0f * L1 * d);
  if (cosBeta < -1.0f || cosBeta > 1.0f) {
    return false;
  }
  float beta = acos(cosBeta);

  float shoulderRad = alpha + beta;
  float shoulderDeg = degrees(shoulderRad);

  // 4) Wrist_ver = -(shoulder + elbow)
  // Since S + E + W = 0 => W = - (S + E)
  // (This ensures the final link remains horizontal in the vertical plane)
  float wristVerDeg = -(shoulderDeg - 90.0f) - elbowDeg;
  // The value 90.0f is an adjustment factor depending on how "horizontal" is defined

  // 5) Final angle assignments
  baseAngle = (int)(baseDegAdj + 0.5f);
  shoulderAngle = (int)(shoulderDeg + 0.5f);
  elbowAngle = (int)(elbowDeg + 0.5f);
  wristAngle = (int)(wristVerDeg + 0.5f);

  return true;
}
