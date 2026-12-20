
import sys
import time

sys.path.append("/home/pi/masterpi_project/reference")

from ros_robot_controller_sdk import Board

board = None

try:
    print("Connecting to MasterPi...")
    board = Board()
    print("Connected.")

    print("Sending one gripper command: Channel 1, 1500 us")
    board.pwm_servo_set_position(1.0, [[1, 1550]])

    print("Command transmitted. Observe the gripper.")
    time.sleep(1.5)

    print("Test command completed.")

except KeyboardInterrupt:
    print("Interrupted.")

except Exception as error:
    print("Error:", error)

finally:
    if board is not None:
        try:
            board.port.close()
            print("Connection closed.")
        except Exception as error:
            print("Cleanup warning:", error)
