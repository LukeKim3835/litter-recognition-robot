"""
Provides the inverse kinematics calculations for a 3-link robotic arm.

"""

import math

# ------------------------------------------------
# Robot Parameters 
# ------------------------------------------------
L1 = 128  # Length from shoulder to elbow (mm)
L2 = 128  # Length from elbow to wrist (mm)
L3 = 185  # Length from wrist (mm) to gripper tip (mm)

SHOULDER_OFFSET = 3   # Vertical offset from floor to shoulder joint (cm)
BASE_OFFSET_X = -50  # Horizontal offset along the X-axis (mm)
BASE_OFFSET_Y = -40  # Horizontal offset along the Y-axis (mm)

def inverse_kinematics_3link(x, y, z_floor):
    """Calculate inverse kinematics for a 3-link robot arm with a wrist.
    
    This function converts a desired end-effector position (x, y, z) in Cartesian coordinates
    to joint angles for a 3-link robot arm with a base rotation, shoulder, elbow, and wrist.
    
    Coordinate system:
        - Origin is at the base of the robot arm.
        - X-axis: Positive values extend forward from the base.
        - Y-axis: Positive values extend to the left, negative to the right.
        - Z-axis: Positive values extend upward from the floor.
    
    Robot arm components:
        - Base: Rotates in the XY plane (horizontal).
        - Shoulder: First joint after the base, rotates in the XZ plane.
        - Elbow: Second joint, rotates in the same plane as the shoulder.
        - Wrist: Third joint before the end-effector, maintains horizontal orientation.
    
    Parameters:
        x (float): Target position along the X-axis (front-back).
        y (float): Target position along the Y-axis (left-right).
        z_floor (float): Target position along the Z-axis from the floor.
    
    Returns:
        tuple: 6 integers representing servo angles in degrees:
            (base_angle, shoulder_angle, elbow_angle, wrist_angle, wrist_rotation, gripper)
        None: If the target position is unreachable.
    """
    # Constants for math operations
    PI = math.pi
    HALF_PI = PI / 2
    
    # Adjust X and Y by the horizontal offsets
    x_adj = x - BASE_OFFSET_X
    y_adj = y - BASE_OFFSET_Y
    
    # Calculate base angle
    r = math.sqrt(x_adj**2 + y_adj**2)
    theta = math.atan2(y_adj, x_adj)
    
    # Compute base angle in degrees
    base_rad = theta
    base_deg = math.degrees(base_rad)
    
    # Convert to a servo-friendly range (0 to 180)
    base_angle = 90.0 - base_deg

    print(f"ROBOTICS: base_angle = {base_angle}")
    
    # Clamp base angle
    base_angle = max(min(base_angle, 180), 0)

    print(f"ROBOTICS: base_angle = {base_angle}")
    
    # Adjust Z by the shoulder offset
    z_local = z_floor - SHOULDER_OFFSET
    
    # Transform coordinates to the plane of the arm
    x_plane = r
    z_plane = z_local
    
    # We want the end effector to be horizontal (phi = 0)
    phi = 0  # Horizontal orientation in radians
    
    # Find the coordinate for the wrist
    wrist_x = x_plane - L3 * math.cos(phi)
    wrist_z = z_plane - L3 * math.sin(phi)
    
    # Get polar coordinates of the wrist
    # Note: Use atan2 to get the correct quadrant
    alpha = math.atan2(wrist_z, wrist_x)
    R = math.sqrt(wrist_x**2 + wrist_z**2)
    
    print(f"ROBOTICS: alpha = {alpha}")
    print(f"ROBOTICS: R = {R}")
    print(f"ROBOTICS: L1 + L2 = {L1 + L2}")
    print(f"ROBOTICS: abs(L1 - L2) = {abs(L1 - L2)}")
    
    # Check if the target is reachable
    if R > (L1 + L2) or R < abs(L1 - L2):
        return None
    
    # Calculate the inner angle of the shoulder using law of cosines
    cos_beta = (R**2 + L1**2 - L2**2) / (2 * R * L1)
    if not (-1 <= cos_beta <= 1):
        return None
    beta = math.acos(cos_beta)
    print(f"ROBOTICS: beta = {beta}")
    # Calculate the inner angle of the elbow using law of cosines
    cos_gamma = (L1**2 + L2**2 - R**2) / (2 * L1 * L2)
    if not (-1 <= cos_gamma <= 1):
        return None
    gamma = math.acos(cos_gamma)
    print(f"ROBOTICS: gamma = {gamma}")
    # Solve the angles of the arm
    # Important: For shoulder_rad, we need to ensure it results in positive degrees
    # The original calculation alpha - beta can give negative values
    
    # First solution attempt
    shoulder_rad = alpha - beta
    elbow_rad = PI - gamma
    wrist_rad = phi - shoulder_rad - elbow_rad
    
    # Convert to degrees
    shoulder_deg = math.degrees(shoulder_rad)
    elbow_deg = math.degrees(elbow_rad)
    wrist_deg = math.degrees(wrist_rad)
    print(f"ROBOTICS: shoulder_deg = {shoulder_deg}")
    print(f"ROBOTICS: elbow_deg = {elbow_deg}")
    print(f"ROBOTICS: wrist_deg = {wrist_deg}")
    # If shoulder angle is negative, try the alternative solution
    if shoulder_deg < 0 or not (0 <= shoulder_deg <= 180) or not (0 <= elbow_deg <= 180) or not (0 <= wrist_deg <= 180):
        # Try the second solution
        shoulder_rad = alpha + beta
        elbow_rad = -elbow_rad
        wrist_rad = phi - shoulder_rad - elbow_rad
        print(f"ROBOTICS: shoulder_rad = {shoulder_rad}")
        print(f"ROBOTICS: elbow_rad = {elbow_rad}")
        print(f"ROBOTICS: wrist_rad = {wrist_rad}")
        # Convert to degrees
        shoulder_deg = math.degrees(shoulder_rad)
        elbow_deg = math.degrees(elbow_rad)
        wrist_deg = math.degrees(wrist_rad)
        print(f"ROBOTICS: shoulder_deg = {shoulder_deg}")
        print(f"ROBOTICS: elbow_deg = {elbow_deg}")
        print(f"ROBOTICS: wrist_deg = {wrist_deg}")
        
        # Check if second solution is in range
        if not (0 <= shoulder_deg <= 180) or not (0 <= elbow_deg <= 180) or not (0 <= wrist_deg <= 180):
            # If both solutions fail, try a third approach - adjust coordinate system
            # Sometimes we need to invert the Z axis direction for the calculation
            alpha = math.atan2(-wrist_z, wrist_x)  # Invert Z
            
            shoulder_rad = alpha - beta
            elbow_rad = PI - gamma
            wrist_rad = -phi - shoulder_rad - elbow_rad  # Note: phi is negated for inverted Z

            shoulder_deg = math.degrees(shoulder_rad)
            elbow_deg = math.degrees(elbow_rad)
            wrist_deg = math.degrees(wrist_rad)
            print(f"ROBOTICS: shoulder_deg = {shoulder_deg}")
            print(f"ROBOTICS: elbow_deg = {elbow_deg}")
            print(f"ROBOTICS: wrist_deg = {wrist_deg}")
            # If this also fails, the position is unreachable
            if not (0 <= shoulder_deg <= 180) or not (0 <= elbow_deg <= 180) or not (0 <= wrist_deg <= 180):
                print(f"ROBOTICS: shoulder_deg = {shoulder_deg}")
                print(f"ROBOTICS: elbow_deg = {elbow_deg}")
                print(f"ROBOTICS: wrist_deg = {wrist_deg}")
                return None
    
    # Clamp to ensure values are in range
    S = max(min(shoulder_deg, 180), 0)
    E = max(min(elbow_deg, 180), 0)
    W = max(min(wrist_deg, 180), 0)
    
    # Default wrist rotation and gripper angles
    wrist_rot = 90
    gripper = 73
    
    return (int(base_angle), int(S), int(E), int(W), wrist_rot, gripper)




def simple_inverse_kinematics(x, y, z_floor):
    """Calculate inverse kinematics for a 3-link robot arm with a wrist.
    
    This function converts a desired end-effector position (x, y, z) in Cartesian coordinates
    to joint angles for a 3-link robot arm with a base rotation, shoulder, elbow, and wrist.
    
    """

    # Calculate base angle
    r = math.sqrt(x**2 + y**2)
    theta = math.atan2(y, x)
    
    # Compute base angle in degrees
    base_rad = theta
    base_deg = abs(math.degrees(base_rad))

    c = 12.8
    a = 12.8
    d = 15  # this is the distance to object from base.
    h = 4
    b = math.sqrt(d**2 + h**2)
    alpha_rad = math.acos((b**2 + c**2 - a**2) / (2 * b * c))
    beta_rad = math.pi - math.acos((a**2 + c**2 - b**2) / (2 * a * c))

    beta_deg = math.degrees(beta_rad)
    beta_deg = 180 - beta_deg

    A_prime = math.atan(h / d)
    alpha = alpha_rad - A_prime
    print(f"ROBOTICS: A_prime = {math.degrees(A_prime)}")
    
    alpha_deg = math.degrees(alpha)
    shoulder_deg = alpha_deg
    elbow_deg = beta_deg

    return (base_deg, shoulder_deg, elbow_deg, 0, 90, 73)


    

if __name__ == "__main__":
    # x: front-back (0,35)
    # y: left-right (0,35)
    # z: up-down (?,?)
    x,y,z = (12, 0, 5)
    angles = inverse_kinematics_3link(x,y,z)
    print(angles)