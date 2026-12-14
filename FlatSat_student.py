"""
The Python code you will write for this module should read
acceleration data from the IMU. When a reading comes in that surpasses
an acceleration threshold (indicating a shake), your Pi should pause,
trigger the camera to take a picture, then save the image with a
descriptive filename. You may use GitHub to upload your images automatically,
but for this activity it is not required.

The provided functions are only for reference, you do not need to use them. 
You will need to complete the take_photo() function and configure the VARIABLES section
"""

#AUTHOR: Eric Sun
#DATE: 12-14-2026

#import libraries
import time
import board
from adafruit_lsm6ds.lsm6dsox import LSM6DSOX as LSM6DS
from adafruit_lis3mdl import LIS3MDL
from git import Repo
from picamera2 import Picamera2

#VARIABLES
THRESHOLD = 15      #Any desired value from the accelerometer
REPO_PATH = "/home/esun/Desktop/MITCubeSat" #Put github repo path here. Can test locally w/o repo by setting to following "/home/esun"
FOLDER_PATH = "Images"

#imu and camera initialization
i2c = board.I2C()
accel_gyro = LSM6DS(i2c)
mag = LIS3MDL(i2c, address=0x1C)
picam2 = Picamera2()


def git_push():
    """
    This function is complete. Stages, commits, and pushes new images to your GitHub repo.
    """
    try:
        repo = Repo(REPO_PATH)
        origin = repo.remote('origin')
        print('added remote')
        origin.pull()
        print('pulled changes')
        repo.git.add(REPO_PATH + FOLDER_PATH)
        repo.index.commit('New Photo')
        print('made the commit')
        origin.push()
        print('pushed changes')
    except:
        print('Couldn\'t upload to git')


def img_gen(name):
    """
    This function is complete. Generates a new image name.

    Parameters:
        name (str): your name ex. MasonM
    """
    t = time.strftime("_%H%M%S")
    imgname = (f'{REPO_PATH}/{FOLDER_PATH}/{name}{t}.jpg')
    return imgname


def take_photo():
    """
    Takes a photo when the FlatSat is shaken.
    """
    # 1. Start the camera BEFORE the loop
    config = picam2.create_still_configuration()
    picam2.configure(config)
    picam2.start()
    time.sleep(2)  # Give auto-exposure 2 seconds to adjust

    # 2. Use try/finally so picam2.stop() actually runs when you press Ctrl+C
    try:
        while True:
            accelx, accely, accelz = accel_gyro.acceleration
            print(f"X: {accelx:6.2f} | Y: {accely:6.2f} | Z: {accelz:6.2f}", end="\r", flush=True)

            # Check if any axis exceeds the shake threshold
            if abs(accelx) > THRESHOLD or abs(accely) > THRESHOLD or abs(accelz) > THRESHOLD:
                print("\nShake detected! Stabilizing...")
                time.sleep(1)  # Pause briefly so the camera isn't blurry from the shake
                
                name = "EricS"  # Replace with your First Name, Last Initial
                filepath = img_gen(name)
                
                # Capture and save the photo
                picam2.capture_file(filepath)
                print(f"Photo saved to {filepath}")
                
                # Push photo to GitHub (comment out if not using Git)
                #git_push()
                
                # Pause to prevent taking multiple photos from a single shake
                time.sleep(2)

            # Small pause to prevent maxing out the Raspberry Pi's CPU
            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\nStopping program...")
    finally:
        picam2.stop()

def main():
    take_photo()


if __name__ == '__main__':
    main()