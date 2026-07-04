# Constants to be used by the main stereo vision logic defined here

# Important camera constants
WIDTH = 640 # can be changed later if not suitable
HEIGHT = 480 # can be changed later if not suitable
FPS = 60 # frames per second of the video feed
VIDEO_FEED_IMAGE_SIZE = (WIDTH, HEIGHT) # Video feed size which is just the width by the height in a tuple
BASELINE = 12 # Fill this in with the baseline distance between the center of the cameras once cameras have been decided (in cm)

# Necessary calibration parameters
CHESSBOARD_SIZE = (8, 6) # Col x Row depending on internal chess board corners
SQUARE_SIZE = 25 # Size of each square side on the chess board pattern (in mm)

# Directory paths to images and params (Relative to the main script in the controller directory)
LEFT_IMAGES_PATH = "../resources/images/images-left/" # path to left calibration images
RIGHT_IMAGES_PATH = "../resources/images/images-right/" # path to right calibration images
CALIBRATION_PARAMS_PATH = "../stereo_vision/resources/parameters/calibration.npz" # path to calibration parameters that can be loaded