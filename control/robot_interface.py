
import sys
import time

sys.path.append("/home/pi/masterpi_project/reference")

from ros_robot_controller_sdk import Board


class RobotInterface:

    DRIVE_SPEED = 22

    MOTOR_CHANNELS = [1, 2, 3, 4]

    ARM_PRESETS = {
        "pre_grasp": [
            [3, 784],
            [4, 2120],
            [5, 2180],
            [6, 1535]
        ],

        "lift": [
            [3, 784],
            [4, 2120],
            [5, 1305],
            [6, 1535]
        ],

        "place_position": [
            [3, 784],
            [4, 2120],
            [5, 2250],
            [6, 1535]
        ],
        "observation_home": [
            [3, 679], [4, 1945],
            [5, 1530], [6, 1500]
        ],

        "hover": [
            [3, 695], [4, 2215],
            [5, 780], [6, 1500]
        ],

        "pick": [
            [3, 550], [4, 2215],
            [5, 780], [6, 1500]
        ],

        "place": [
            [3, 695], [4, 2215],
            [5, 920], [6, 1350]
        ]
    }

    GRIPPER_OPEN = 1850
    GRIPPER_CLOSE = 1250


    def __init__(self):
        self.board = None

    def connect(self):

        if self.board is not None:
            print("Board already connected.")
            return

        print("Connecting to MasterPi...")

        self.board = Board()
        self.board.enable_reception()
        self.stop()

        print("MasterPi connected successfully.")

    def initialize_observation(self):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.set_arm_pose("observation_home")
        self.open_gripper()

        print("Observation pose initialized.")

    def prepare_grasp(self):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.open_gripper()
        self.set_arm_pose("pre_grasp")

        print("Robot is in pre-grasp position.")

    def grasp_cube(self):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.close_gripper()
        print("Gripper closed. Cube grasp command completed.")

    def lift_cube(self):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.set_arm_pose("lift")
        print("Lift command completed.")

    def wait_for_servo_position(
        self,
        channel,
        target,
        tolerance=10,
        stable_readings=5,
        poll_interval=0.1,
        timeout=8.0
    ):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        start_time = time.monotonic()
        stable_count = 0

        while time.monotonic() - start_time < timeout:
            current = self.board.pwm_servo_read_position(channel)

            if abs(current - target) <= tolerance:
                stable_count += 1

            else:
                stable_count = 0

            print(
                f"Servo {channel}: {current} "
                f"(target: {target}, stable: {stable_count}/{stable_readings})"
            )

            if stable_count >= stable_readings:
                return True

            time.sleep(poll_interval)
        return False

    def place_cube(self):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.set_arm_pose("place_position")

        settled = self.wait_for_servo_position(
            channel=5,
            target=2250,
            tolerance=10,
            stable_readings=5,
            poll_interval=0.1,
            timeout=8.0
        )

        if not settled:
            print("WARNING: Placement position not reached.")
            print("Gripper remains closed. Manual inspection required.")
            return False

        print("Placement position reached.")

        self.open_gripper()
        time.sleep(0.5)

        print("Placement command completed.")
        return True

    def return_to_observation(self):
        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.set_arm_pose("observation_home")
        print("Returned to observation pose.")

    def stop(self):

        if self.board is None:
            return

        self.board.set_motor_duty([
            [1, 0], [2, 0],
            [3, 0], [4, 0]
        ])

    def drive(self, commands, duration):

        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        if duration <= 0 or duration > 3:
            raise ValueError("Duration must be greater than 0 and up to 3 seconds.")

        try:
            self.board.set_motor_duty(commands)
            time.sleep(duration)

        finally:
            self.stop()

    def move_forward(self, duration=0.2):

        s = self.DRIVE_SPEED

        self.drive([
            [1, s], [2, s],
            [3, -s], [4, -s]
        ], duration)

    def move_backward(self, duration=0.2):

        s = self.DRIVE_SPEED

        self.drive([
            [1, -s], [2, -s],
            [3, s], [4, s]
        ], duration)

    def strafe_left(self, duration=0.2):

        s = self.DRIVE_SPEED

        self.drive([
            [1, s], [2, -s],
            [3, s], [4, -s]
        ], duration)

    def strafe_right(self, duration=0.2):

        s = self.DRIVE_SPEED

        self.drive([
            [1, -s], [2, s],
            [3, -s], [4, s]
        ], duration)

    def rotate_left(self, duration=0.2):

        s = self.DRIVE_SPEED

        self.drive([
            [1, -s], [2, -s],
            [3, -s], [4, -s]
        ], duration)

    def rotate_right(self, duration=0.2):

        s = self.DRIVE_SPEED

        self.drive([
            [1, s], [2, s],
            [3, s], [4, s]
        ], duration)

    def set_servo(self, channel, position, duration=0.5):

        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        self.board.pwm_servo_set_position(
            duration,
            [[channel, position]]
        )

    def set_arm_pose(self, name):

        if self.board is None:
            raise RuntimeError("Connect to MasterPi first.")

        if name not in self.ARM_PRESETS:
            raise ValueError(f"Unknown arm preset: {name}")

        self.board.pwm_servo_set_position(
            0.8,
            self.ARM_PRESETS[name]
        )

    def open_gripper(self):

        self.set_servo(1, self.GRIPPER_OPEN, 0.4)

    def close_gripper(self):

        self.set_servo(1, self.GRIPPER_CLOSE, 0.4)

    def disconnect(self):

        if self.board is None:
            return

        try:
            self.stop()
        finally:
            try:
                self.board.enable_reception(False)
                time.sleep(0.1)
                self.board.port.close()
            finally:
                self.board = None
                print("MasterPi disconnected.")


if __name__ == "__main__":

    print("Robot interface module loaded.")
    print("No hardware commands executed.")
