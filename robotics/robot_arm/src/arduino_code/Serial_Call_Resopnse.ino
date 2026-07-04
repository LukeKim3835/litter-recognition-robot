int analogSensor1 = 0;   // first analog sensor
int analogSensor2 = 0;   // second analog sensor
int digitalSensor = 0;   // digital sensor
int receivedByte = 0;    // received serial byte

void setup() {
  // start the serial port at 9600 bps:
  Serial.begin(9600);
  while (!Serial) {
    ;  // wait for the serial port to connect. Needed for native USB port only
  }

  pinMode(2, INPUT);   // digital sensor is connected to digital pin 2
  establishContact();  // send a byte to establish contact until the receiver responds
}

void loop() {
  // if a valid byte is received, read the analog inputs:
  if (Serial.available() > 0) {
    // get the received byte:
    receivedByte = Serial.read();
    // read the first analog input, divide by 4 to make the range 0-255:
    analogSensor1 = analogRead(A0) / 4;
    // wait 10ms to let the ADC recover:
    delay(10);
    // read the second analog input, divide by 4 to make the range 0-255:
    analogSensor2 = analogRead(1) / 4;
    // read the switch, map it to 0 or 255:
    digitalSensor = map(digitalRead(2), 0, 1, 0, 255);
    // send sensor values:
    Serial.write(analogSensor1);
    Serial.write(analogSensor2);
    Serial.write(digitalSensor);
  }
}

void establishContact() {
  while (Serial.available() <= 0) {
    Serial.print('A');  // send a capital A
    delay(300);
  }
}
