
import math


# ============================================================
# GOAL STATE REPRESENTATION
# ============================================================

# Desired object positions (X, Y) in centimetres.
# These are provisional demonstration targets.

goal_state = {
    "O1": (30, 70),
    "O2": (50, 70),
    "O3": (45, 55)
}


# ============================================================
# POSITION ERROR CALCULATION
# ============================================================

def calculate_position_error(current, goal):

    x1, y1 = current
    x2, y2 = goal

    return math.sqrt(
        (x2 - x1)**2 +
        (y2 - y1)**2
    )


# ============================================================
# GOAL STATE COMPARISON
# ============================================================

def compare_states(current_state, goal_state, tolerance):

    objects_to_move = []
    objects_at_goal = []

    for object_id in goal_state:

        if object_id not in current_state:
            continue

        current_position = current_state[object_id]
        target_position = goal_state[object_id]

        error = calculate_position_error(
            current_position,
            target_position
        )

        if error <= tolerance:
            objects_at_goal.append(object_id)
        else:
            objects_to_move.append(object_id)

    return objects_at_goal, objects_to_move


# ============================================================
# STANDALONE SOFTWARE TEST
# ============================================================

if __name__ == "__main__":

    test_current_state = {
        "O1": (30, 30),
        "O2": (65, 30),
        "O3": (45, 45)
    }

    TEST_TOLERANCE = 2.0

    objects_at_goal, objects_to_move = compare_states(
        test_current_state,
        goal_state,
        TEST_TOLERANCE
    )

    print("\n========== GOAL STATE ANALYSIS ==========")

    for object_id in goal_state:

        current = test_current_state[object_id]
        target = goal_state[object_id]

        error = calculate_position_error(
            current,
            target
        )

        print(f"\nObject: {object_id}")
        print(f"Current position: {current}")
        print(f"Goal position: {target}")
        print(f"Position error: {error:.2f} cm")

    print("\n========== TASK STATUS ==========")
    print("Objects already at goal:", objects_at_goal)
    print("Objects requiring movement:", objects_to_move)
