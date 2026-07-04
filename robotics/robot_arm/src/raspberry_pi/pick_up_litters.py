import serial
import time

# Open serial port without resetting Arduino
ser = serial.Serial('/dev/ttyACM0', 9600)
time.sleep(2)  # Wait for Arduino to initialize


def send_command(command, delay_time=2):
    ser.write(command.encode())
    time.sleep(delay_time)  # Wait for the command to be processed

try:
    # Send reset command
    send_command('r')

    # Send other commands
    send_command('q')
    send_command('s')
    send_command('e')
    send_command('o')
    send_command('q')

finally:
    ser.close()
