
import csv
import os
from datetime import datetime

from perception.workspace_observer import observe_workspace
from planning.state_machine import run_planned_tasks


LOG_FILE = "experiments/live_pipeline_log.csv"


def log_experiment(observation, results, planning_allowed):

    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    localization = observation.get("localization", {})
    if not isinstance(localization, dict):
        localization = {}

    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "observation_valid": observation.get("valid", False),
        "homography_valid": observation.get("homography_valid", False),
        "marker_ids": str(localization.get("marker_ids", [])),
        "inlier_count": localization.get("inlier_count", ""),
        "mean_error_cm": localization.get("mean_error_cm", ""),
        "max_error_cm": localization.get("max_error_cm", ""),
        "O1_status": observation.get("object_status", {}).get("O1", ""),
        "O1_position": str(observation.get("current_state", {}).get("O1", "")),
        "O2_status": observation.get("object_status", {}).get("O2", ""),
        "O2_position": str(observation.get("current_state", {}).get("O2", "")),
        "O3_status": observation.get("object_status", {}).get("O3", ""),
        "O3_position": str(observation.get("current_state", {}).get("O3", "")),
        "planning_allowed": planning_allowed,
        "execution_results": str(results)
    }

    file_exists = os.path.isfile(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=row.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)

    print("\nExperiment logged:", LOG_FILE)


def main():

    print("\n========== LIVE PERCEPTION ==========")

    observation = observe_workspace()

    homography_valid = observation.get("homography_valid", False)
    current_state = observation.get("current_state", {})
    object_status = observation.get("object_status", {})

    print("Observation valid:", observation.get("valid", False))
    print("Homography valid:", homography_valid)
    print("Object status:", object_status)
    print("Current state:", current_state)

    # Planning is allowed only with a valid homography and complete state.
    required_objects = ("O1", "O2", "O3")

    planning_allowed = (
        homography_valid
        and all(object_id in current_state for object_id in required_objects)
    )

    print("\n========== TASK PLANNING ==========")

    results = run_planned_tasks(
        current_state=current_state,
        tolerance=2.0,
        homography_valid=homography_valid
    )

    print("\n========== PIPELINE RESULT ==========")
    print("Planning allowed:", planning_allowed)
    print("Execution results:", results)

    log_experiment(observation, results, planning_allowed)


if __name__ == "__main__":
    main()
