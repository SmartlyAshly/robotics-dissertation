import sys
import time
import queue
import struct

sys.path.append("/home/pi/masterpi_project/reference")

from ros_robot_controller_sdk import Board, PacketFunction

board = None

try:
    print("Connecting to MasterPi...")
    board = Board()
    board.enable_reception(True)

    time.sleep(0.5)

    # Clear any old responses
    while True:
        try:
            board.pwm_servo_queue.get_nowait()
        except queue.Empty:
            break

    print("Requesting PWM servo 1 position...")

    board.buf_write(
        PacketFunction.PACKET_FUNC_PWM_SERVO,
        [0x05, 1]
    )

    try:
        response = board.pwm_servo_queue.get(timeout=2)

        print("Raw response:", list(response))

        if len(response) == 4:
            servo_id, command, position = struct.unpack("<BBH", response)
            print("Servo ID:", servo_id)
            print("Command:", hex(command))
            print("Position:", position)
        else:
            print("Unexpected response length:", len(response))

    except queue.Empty:
        print("No PWM servo response received.")

finally:
    if board is not None:
        board.enable_reception(False)
        board.port.close()
        print("Serial port closed.")
