# SCRIPT TO CAPTURE CHESSBOARD PICTURE OF BOTH THE LEFT AND THE RIGHT CAMERAS AND SAVE THEM IN THE CORRECT DIRECTORIES
import cv2
import os
import glob
import argparse
from .constants import WIDTH, HEIGHT, FPS

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Allows users to capture pictures which will be used for camera calibration!")

    parser.add_argument("--clear", action='store_true', help="Clears all images in the directory before capturing images")
    parser.add_argument("--start", type=int, default=1, help="Starting number of the image, e.g left-image-{start}")

    args = parser.parse_args()

    cam1 = cv2.VideoCapture(0)
    cam2 = cv2.VideoCapture(2)

    cam1.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cam1.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
    cam1.set(cv2.CAP_PROP_FPS, FPS)
    cam2.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cam2.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
    cam2.set(cv2.CAP_PROP_FPS, FPS)

    count = args.start

    # These 2 paths are made assuming that this script will be called in this directory (This can be changed later)
    left_path = '../resources/images/images-left'
    right_path = '../resources/images/images-right'

    # If images already exist and this script is run then remove those images
    if os.listdir(left_path) and args.clear:
        for left_file in glob.glob(left_path + '/*.jpg'):
            os.remove(left_file)

    if os.listdir(right_path) and args.clear:
        for right_file in glob.glob(right_path + '/*.jpg'):
            os.remove(right_file)

    while cam1.isOpened() and cam2.isOpened():
        ret1, frame1 = cam1.read()
        ret2, frame2 = cam2.read()

        #frame1 = cv2.flip(frame1, 1) # TODO Remove this once the cameras start working
        frame2 = cv2.resize(frame2, (WIDTH, HEIGHT))

        k = cv2.waitKey(5)

        if k == ord('q'):
            break
        elif k == ord('s'):
            # left_test_path = f"../resources/images/test-images/left-image-test-{count:02}.jpg"
            # right_test_path = f"../resources/images/test-images/right-image-test-{count:02}.jpg"

            cv2.imwrite(os.path.join(left_path, f"left-image-{count:02}.jpg"), frame1)
            cv2.imwrite(os.path.join(right_path, f"right-image-{count:02}.jpg"), frame2)
            print(f"left and right image {count} saved!")
            count += 1

        cv2.imshow("left image", frame1)
        cv2.imshow("right image", frame2)

    cam1.release()
    cam2.release()
    cv2.destroyAllWindows()