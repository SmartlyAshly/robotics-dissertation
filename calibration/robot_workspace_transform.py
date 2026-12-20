
"""
Robot-to-workspace coordinate transformation.

V0 calibration:
- Approximate robot position from physical measurements.
- Robot heading points towards the midpoint of the workspace near edge.
- All distances are in centimetres.
- No hardware commands are executed.
"""

import math

# Workspace coordinate frame
WORKSPACE_WIDTH_CM = 60.96
WORKSPACE_DEPTH_CM = 81.28

# Provisional robot pose in workspace coordinates
ROBOT_X_CM = 54.33
ROBOT_Y_CM = -33.35
ROBOT_HEADING_DEG = 125.6

THETA = math.radians(ROBOT_HEADING_DEG)


def workspace_to_robot(x_w, y_w):
    """
    Convert workspace coordinates into robot-base coordinates.

    Workspace: +X right, +Y far.
    Robot: +X forward, +Y left.
    """

    dx = x_w - ROBOT_X_CM
    dy = y_w - ROBOT_Y_CM

    x_r = math.cos(THETA) * dx + math.sin(THETA) * dy
    y_r = -math.sin(THETA) * dx + math.cos(THETA) * dy

    return x_r, y_r


def robot_to_workspace(x_r, y_r):
    """Convert robot-base coordinates into workspace coordinates."""

    x_w = (
        ROBOT_X_CM
        + math.cos(THETA) * x_r
        - math.sin(THETA) * y_r
    )

    y_w = (
        ROBOT_Y_CM
        + math.sin(THETA) * x_r
        + math.cos(THETA) * y_r
    )

    return x_w, y_w


if __name__ == "__main__":

    print("Robot-workspace transformation V0")
    print("----------------------------------")

    # The robot is assumed to face the near-edge midpoint.
    midpoint = (WORKSPACE_WIDTH_CM / 2, 0)

    result = workspace_to_robot(*midpoint)

    print(f"Near-edge midpoint in robot frame: {result}")

    # Round-trip validation
    original = (40.0, 30.0)
    robot_coords = workspace_to_robot(*original)
    recovered = robot_to_workspace(*robot_coords)

    print(f"\nOriginal workspace point: {original}")
    print(f"Robot coordinates: {robot_coords}")
    print(f"Recovered workspace point: {recovered}")

    assert math.isclose(original[0], recovered[0], abs_tol=1e-6)
    assert math.isclose(original[1], recovered[1], abs_tol=1e-6)

    print("\nRound-trip transformation test PASSED.")
