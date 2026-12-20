
from planning.goal_state import (
    goal_state,
    compare_states
)

from calibration.workspace_map import (
    WORKSPACE_WIDTH_CM,
    WORKSPACE_DEPTH_CM
)

import math


TEST_TOLERANCE = 2.0

REQUIRED_OBJECTS = ("O1", "O2", "O3")


def validate_goal_state(goal_state):

    invalid_objects = []

    for object_id in REQUIRED_OBJECTS:

        if object_id not in goal_state:
            invalid_objects.append(object_id)
            continue

        position = goal_state[object_id]

        if (
            not isinstance(position, (tuple, list))
            or len(position) != 2
        ):
            invalid_objects.append(object_id)
            continue

        try:
            x, y = float(position[0]), float(position[1])
        except (TypeError, ValueError):
            invalid_objects.append(object_id)
            continue

        if not (math.isfinite(x) and math.isfinite(y)):
            invalid_objects.append(object_id)
            continue

        if not (
            0 <= x <= WORKSPACE_WIDTH_CM
            and 0 <= y <= WORKSPACE_DEPTH_CM
        ):
            invalid_objects.append(object_id)

    return len(invalid_objects) == 0, invalid_objects


def validate_current_state(current_state):
    """
    Ensure every required object has a valid localized position.
    """

    if not isinstance(current_state, dict):
        return False, list(REQUIRED_OBJECTS)

    invalid_objects = []

    for object_id in REQUIRED_OBJECTS:

        if object_id not in current_state:
            invalid_objects.append(object_id)
            continue

        position = current_state[object_id]

        if (
            not isinstance(position, (tuple, list))
            or len(position) != 2
        ):
            invalid_objects.append(object_id)
            continue

        try:
            x, y = float(position[0]), float(position[1])
        except (TypeError, ValueError):
            invalid_objects.append(object_id)
            continue

        if not (math.isfinite(x) and math.isfinite(y)):
            invalid_objects.append(object_id)
            continue

        if not (
            0 <= x <= WORKSPACE_WIDTH_CM
            and 0 <= y <= WORKSPACE_DEPTH_CM
        ):
            invalid_objects.append(object_id)

    return len(invalid_objects) == 0, invalid_objects


def generate_tasks(current_state, goal_state, tolerance):

    # Validate current perception state.
    state_valid, invalid_objects = validate_current_state(
        current_state
    )

    if not state_valid:
        raise ValueError(
            "Cannot generate tasks: current state is incomplete "
            f"or invalid. Affected objects: {invalid_objects}"
        )

    # Validate target configuration.
    goals_valid, invalid_goals = validate_goal_state(
        goal_state
    )

    if not goals_valid:
        raise ValueError(
            f"Invalid goal positions for objects: {invalid_goals}"
        )

    if not math.isfinite(float(tolerance)) or tolerance < 0:
        raise ValueError("Tolerance must be a non-negative finite number.")

    # Compare current and desired configurations.
    objects_at_goal, objects_to_move = compare_states(
        current_state,
        goal_state,
        tolerance
    )

    tasks = []

    for object_id in objects_to_move:

        task = {
            "object_id": object_id,
            "start_position": current_state[object_id],
            "target_position": goal_state[object_id],
            "action": "pick_and_place"
        }

        tasks.append(task)

    return tasks


if __name__ == "__main__":

    # Temporary standalone test data.
    test_current_state = {
        "O1": (30, 30),
        "O2": (55, 30),
        "O3": (45, 45)
    }

    valid, invalid = validate_current_state(
        test_current_state
    )

    if not valid:
        print("Current state incomplete or invalid.")
        print("Affected objects:", invalid)

    else:
        tasks = generate_tasks(
            test_current_state,
            goal_state,
            TEST_TOLERANCE
        )

        print("\n========== GENERATED TASKS ==========")

        if not tasks:
            print("No rearrangement tasks required.")

        else:
            for index, task in enumerate(tasks, start=1):

                print(f"\nTASK {index}")
                print("Object:", task["object_id"])
                print("Start position:", task["start_position"])
                print("Target position:", task["target_position"])
                print("Required action:", task["action"])

        print("\nTotal tasks generated:", len(tasks))
