import unittest
from serial import Serial
import time
import os
from unittest.mock import patch, MagicMock

class TestRaspberryPiSerial(unittest.TestCase):

    def setUp(self):
        self.patcher_serial = patch('serial.Serial')
        self.mock_serial_class = self.patcher_serial.start()
        self.mock_serial_instance = self.mock_serial_class.return_value

        # Mock time.sleep to speed up tests
        self.patcher_time = patch('time.sleep', return_value=None)
        self.mock_time_sleep = self.patcher_time.start()
        
        try:
            self.ser = Serial('/dev/ttyACM0', 9600)
            self.ser.flushInput()
        except Exception as e:
            # Skip all of the tests if the Serial connection fails.
            self.skipTest(f"Skipping tests in {os.path.basename(__file__)} due to failed Serial connection: {e}")

    def tearDown(self):
        self.patcher_serial.stop()
        self.patcher_time.stop()
        if hasattr(self, 'ser') and self.ser:
            self.ser.close()

    def test_send_command(self):
        commands = ['u', 'd', 'u', 'd']
        delay_time = 1

        
        def send_command(command, delay_time=1):
            print(f"Sending command: {command}")
            self.ser.write(command.encode())
            time.sleep(delay_time)

        for command in commands:
            with self.subTest(command=command):
                send_command(command, delay_time)
                
                self.ser.write.assert_called_with(command.encode())
                self.ser.write.reset_mock()

       
        self.assertEqual(self.mock_time_sleep.call_count, len(commands))

if __name__ == "__main__":
    unittest.main()
