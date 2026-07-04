#include <Servo.h>

Servo testServo;
int servoPin = 9;       // Connect servo to pin 9
int servoAngle = 90;    // Start at middle position (90 degrees)

void setup() {
  Serial.begin(9600);
  testServo.attach(servoPin);
  testServo.write(servoAngle);  // Move servo to initial position
  delay(1000);                  // Wait for servo to reach position
  Serial.println("Servo Test Initialized");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();

    Serial.print("Received command: ");
    Serial.println(command);

    if (command == 'u') {
      servoAngle = constrain(servoAngle + 10, 0, 180);
      testServo.write(servoAngle);
      Serial.print("Servo angle increased to: ");
      Serial.println(servoAngle);
    } else if (command == 'd') {
      servoAngle = constrain(servoAngle - 10, 0, 180);
      testServo.write(servoAngle);
      Serial.print("Servo angle decreased to: ");
      Serial.println(servoAngle);
    } else {
      Serial.println("Unknown command");
    }
  }
}
