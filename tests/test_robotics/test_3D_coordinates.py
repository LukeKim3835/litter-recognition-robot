import os
import unittest
import time

from robotics.robot_arm.src.raspberry_pi.coordinates_3d.inverse_kinematics import inverse_kinematics_3link
from robotics.robot_arm.src.raspberry_pi.coordinates_3d.serial_communication import (
    initialize_serial,
    send_angles,
    cleanup_serial
)
from robotics.robot_arm.src.raspberry_pi.coordinates_3d.arm_control import safe_move, pick_and_dispose

class TestInverseKinematics(unittest.TestCase):
    # def test_solveIK_in_range(self):
    #     """
    #     Test solveIK with coordinates that are within the robot's reachable range.
    #     """
    #     # Example target coordinates believed to be reachable
    #     x, y, z = 10.0, 15.0, 5.0
        
    #     # # Dummy angles to be overwritten by solveIK
    #     # base, shoulder, elbow, wrist = 90, 90, 90, 90
        
    #     result = inverse_kinematics_3link(x, y, z)
    #     # If it's reachable, we expect result to be a tuple of angles
    #     self.assertIsNotNone(result, "solveIK returned None for in-range coordinates.")
    #     self.assertEqual(len(result), 6, "Expected six angles in result tuple.")

    def test_solveIK_out_of_range(self):
        """
        Test solveIK with coordinates that are clearly outside the robot's reach.
        """
        x, y, z = 1000.0, 1000.0, 1000.0  # Far beyond feasible distance
        # base, shoulder, elbow, wrist = 90, 90, 90, 90
        
        result = inverse_kinematics_3link(x, y, z)
        self.assertIsNone(result, "Expected None for out-of-range coordinates.")

@unittest.skipIf(os.environ.get("CI"), "Skipping serial tests in CI environment")
class TestSerialCommunication(unittest.TestCase):
    def setUp(self):
        """
        Runs before each test in this class.
        Attempts to open a serial connection (if hardware is available).
        """
        self.ser = initialize_serial()
    
    def tearDown(self):
        """
        Runs after each test in this class.
        Closes the serial connection if open.
        """
        if self.ser:
            cleanup_serial(self.ser)
    
    def test_serial_initialization(self):
        """
        Tests whether the serial port is successfully opened.
        """
        self.assertIsNotNone(self.ser, "Serial initialization failed.")
    
    def test_send_angles(self):
        """
        Sends a dummy set of angles to the Arduino.
        """
        if not self.ser:
            self.skipTest("No serial connection available for this test.")
        
        # Sample angles: base=90, shoulder=90, elbow=90, wrist_ver=90, wrist_rot=90, gripper=10
        angles = (90, 90, 90, 90, 90, 10)
        try:
            send_angles(self.ser, angles)
        except Exception as e:
            self.fail(f"send_angles raised an exception: {e}")

@unittest.skipIf(os.environ.get("CI"), "Skipping serial tests in CI environment")
class TestArmControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """
        Open a serial connection once for all tests in this class.
        """
        cls.ser = initialize_serial()
    
    @classmethod
    def tearDownClass(cls):
        """
        Close the serial connection after all tests are done.
        """
        if cls.ser:
            cleanup_serial(cls.ser)

    def test_safe_move(self):
        """
        Calls safe_move with a sample coordinate.
        """
        if not self.ser:
            self.skipTest("No serial connection available for this test.")
        try:
            safe_move(self.ser, 8.0, 3.0, 5.0)
            # We assume it works if no exception.
        except Exception as e:
            self.fail(f"safe_move raised an exception: {e}")

    def test_pick_and_dispose(self):
        """
        Demonstrates pick_and_dispose routine with placeholder coordinates.
        
        """
        if not self.ser:
            self.skipTest("No serial connection available for this test.")
        try:
            pick_and_dispose(
                self.ser,
                tx=10.0, ty=15.0, tz=5.0,       # Target
                can_x=0.0, can_y=15.0, can_z=7.0,   # Bin
                scan_x=10.0, scan_y=0.0, scan_z=10.0
            )
        except Exception as e:
            self.fail(f"pick_and_dispose raised an exception: {e}")

def suite():
    test_suite = unittest.TestSuite()
    test_suite.addTest(unittest.makeSuite(TestInverseKinematics))
    test_suite.addTest(unittest.makeSuite(TestSerialCommunication))
    test_suite.addTest(unittest.makeSuite(TestArmControl))
    return test_suite

if __name__ == "__main__":
    
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite())