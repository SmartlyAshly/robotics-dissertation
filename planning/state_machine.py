
from planning.task_planner import (
    generate_tasks,
    validate_current_state
)

from planning.goal_state import goal_state
from planning.robot_executor import RobotExecutor
from planning.recovery import RecoveryManager


TASK_STATES = [
    "APPROACH",
    "ALIGN",
    "GRASP",
    "LIFT",
    "TRANSPORT",
    "PLACE",
    "VERIFY"
]


def execute_task(task, executor, recovery):

    object_id = task["object_id"]

    print("\n================================")
    print("Executing task for:", object_id)
    print("================================")

    state_actions = {
        "APPROACH": executor.approach,
        "ALIGN": executor.align,
        "GRASP": executor.grasp,
        "LIFT": executor.lift,
        "TRANSPORT": executor.transport,
        "PLACE": executor.place,
        "VERIFY": executor.verify
    }

    for state in TASK_STATES:

        print("\nCurrent state:", state)

        while True:

            try:
                result = state_actions[state](task)

            except Exception as error:
                print("[ERROR]", state, "failed:", error)
                result = False

            if result is True:
                print("[SUCCESS]", state, "completed.")
                recovery.reset_retries(object_id, state)
                break

            print("[FAILURE] Action unsuccessful at:", state)

            if recovery.should_retry(object_id, state):
                print("[RECOVERY] Retrying", state)
                continue

            print("[TASK FAILED]", object_id)
            return "FAILED"

    print("\nTask successfully completed for:", object_id)
    return "SUCCESS"


def run_state_machine(tasks, executor, recovery):

    results = {}

    for task in tasks:

        object_id = task["object_id"]

        result = execute_task(
            task,
            executor,
            recovery
        )

        results[object_id] = result

    return results


def run_planned_tasks(
    current_state,
    tolerance=2.0,
    homography_valid=True
):
    """
    Validate perception state, generate tasks and execute
    the state machine in dry-run mode.

    Physical execution remains disabled.
    """

    # 1. Require valid workspace localization.
    if not homography_valid:
        print("[SAFETY] Workspace localization is invalid.")
        print("[SAFETY] Task execution blocked.")
        return {}

    # 2. Require all three objects to be localized.
    state_valid, invalid_objects = validate_current_state(
        current_state
    )

    if not state_valid:
        print("[SAFETY] Current state is incomplete or invalid.")
        print("[SAFETY] Affected objects:", invalid_objects)
        print("[SAFETY] Task execution blocked.")
        return {}

    # 3. Generate tasks only after validation.
    try:
        tasks = generate_tasks(
            current_state,
            goal_state,
            tolerance
        )

    except (ValueError, TypeError) as error:
        print("[PLANNING ERROR]", error)
        return {}

    if not tasks:
        print("[INFO] No tasks generated.")
        return {}

    # 4. Keep physical execution disabled.
    executor = RobotExecutor(dry_run=True)
    recovery = RecoveryManager(max_retries=2)

    print("\n========== DRY-RUN STATE MACHINE ==========")

    executor.connect()

    try:
        results = run_state_machine(
            tasks,
            executor,
            recovery
        )

    finally:
        executor.disconnect()

    # 5. Execution summary.
    print("\n========== EXECUTION SUMMARY ==========")

    for object_id, result in results.items():
        print(object_id, ":", result)

    return results
