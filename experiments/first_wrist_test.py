import sys
import time

sys.path.append("/home/pi/masterpi_project/reference")

from ros_robot_controller_sdk import Board

board = None

try:
    print("Connecting to MasterPi...")
    board = Board()
    print("Connected.")

    print("Moving wrist (channel 3) to 759 us...")
    board.pwm_servo_set_position(1.0, [[3, 600]])

    time.sleep(1.5)
    print("Wrist test completed.")

except Exception as error:
    print("Error:", error)

finally:
    if board is not None:
        board.port.close()
        print("Connection closed.")
