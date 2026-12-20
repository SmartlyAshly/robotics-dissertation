
import math


OBJECT_IDS = ("O1", "O2", "O3")


def build_current_state(localized_results, homography_valid):
    """
    Convert individually localized perception results into the
    current-state dictionary expected by the task planner.

    A valid homography allows each object to be assessed independently.
    An ambiguous or missing object does not invalidate other objects.

    Returns:
        current_state: {object_id: (x_cm, y_cm)}
        object_status: diagnostic information for each object
    """

    current_state = {}
    object_status = {}

    # Without a valid workspace homography, no object coordinates
    # can safely be used.
    if not homography_valid:
        for object_id in OBJECT_IDS:
            object_status[object_id] = "localization_unavailable"

        return current_state, object_status

    for object_id in OBJECT_IDS:
        data = localized_results.get(object_id)

        if data is None:
            object_status[object_id] = "missing_record"
            continue

        if data.get("status") != "detected":
            object_status[object_id] = data.get("status", "unknown")
            continue

        position = data.get("position_cm")

        if position is None or len(position) != 2:
            object_status[object_id] = "invalid_position"
            continue

        try:
            x = float(position[0])
            y = float(position[1])
        except (TypeError, ValueError):
            object_status[object_id] = "invalid_position"
            continue

        if not math.isfinite(x) or not math.isfinite(y):
            object_status[object_id] = "invalid_position"
            continue

        current_state[object_id] = (x, y)
        object_status[object_id] = "localized"

    return current_state, object_status
