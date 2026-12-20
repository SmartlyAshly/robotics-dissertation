
import cv2
import time
import sys
import os
import numpy as np

# Add project root to Python import path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from perception.color_segmentation import process_image
from planning.perception_adapter import build_current_state
from planning.goal_state import goal_state
from planning.task_planner import (
    generate_tasks,
    validate_current_state,
    validate_goal_state,
    TEST_TOLERANCE
)
from planning.state_machine import run_planned_tasks

CALIBRATION_DIR = os.path.join(
    PROJECT_ROOT,
    "calibration"
)

sys.path.append(CALIBRATION_DIR)

from workspace_localizer import (
    estimate_homography,
    localize_objects
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

CAMERA_ID = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480


# ==========================================
# 2. ARUCO DETECTOR INITIALIZATION
# ==========================================

def initialize_aruco_detector():

    aruco = cv2.aruco

    dictionary = aruco.getPredefinedDictionary(
        aruco.DICT_4X4_50
    )

    parameters = aruco.DetectorParameters()

    parameters.adaptiveThreshWinSizeMin = 3
    parameters.adaptiveThreshWinSizeMax = 35
    parameters.adaptiveThreshWinSizeStep = 4
    parameters.adaptiveThreshConstant = 7

    parameters.cornerRefinementMethod = (
        aruco.CORNER_REFINE_SUBPIX
    )

    parameters.cornerRefinementWinSize = 5
    parameters.cornerRefinementMaxIterations = 30
    parameters.cornerRefinementMinAccuracy = 0.1

    detector = aruco.ArucoDetector(
        dictionary,
        parameters
    )

    return detector


# ==========================================
# 3. ARUCO MARKER DETECTION
# ==========================================

def detect_markers(frame, detector):

    corners, ids, rejected = detector.detectMarkers(frame)

    marker_results = {}

    if ids is not None:

        ids = ids.flatten()

        for marker_corners, marker_id in zip(corners, ids):

            marker_id = int(marker_id)

            points = marker_corners.reshape(4, 2)

            center_x = float(points[:, 0].mean())
            center_y = float(points[:, 1].mean())

            marker_results[marker_id] = {
                "center_px": (
                    round(center_x, 2),
                    round(center_y, 2)
                ),
                "corners_px": points.tolist()
            }

    return marker_results


# ==========================================
# 4. COMBINED PERCEPTION
# ==========================================

def process_frame(frame, detector):

    # ArUco detection
    marker_results = detect_markers(
        frame,
        detector
    )

    # Coloured object detection
    object_results, masks = process_image(
        frame,
        workspace_polygon=None
    )

    combined_results = {
        "markers": marker_results,
        "objects": object_results
    }

    return combined_results, masks


# ==========================================
# 5. VISUALIZATION
# ==========================================

def draw_results(frame, results):

    display = frame.copy()

    # Draw ArUco markers
    for marker_id, data in results["markers"].items():

        points = data["corners_px"]

        points = np.array(
            [
                [int(point[0]), int(point[1])]
                for point in points
            ],
            dtype=np.int32
        )

        cv2.polylines(
            display,
            [points],
            True,
            (0, 255, 0),
            2
        )

        cx, cy = data["center_px"]

        cv2.circle(
            display,
            (int(cx), int(cy)),
            4,
            (0, 0, 255),
            -1
        )

        cv2.putText(
            display,
            f"ID {marker_id}",
            (int(cx) + 5, int(cy) - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 0),
            1
        )

    # Draw coloured objects
    colour_draw = {
        "Red": (0, 0, 255),
        "Blue": (255, 0, 0),
        "Green": (0, 255, 0)
    }

    for object_id, data in results["objects"].items():

        colour = colour_draw[data["colour"]]

        for candidate in data["candidates"]:

            x, y, w, h = candidate["bbox_px"]

            cv2.rectangle(
                display,
                (x, y),
                (x + w, y + h),
                colour,
                2
            )

            cx, cy = candidate["centroid_px"]

            cv2.circle(
                display,
                (cx, cy),
                4,
                colour,
                -1
            )

            cv2.putText(
                display,
                object_id,
                (x, max(y - 5, 15)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                colour,
                2
            )

    return display


# ==========================================
# 6. TERMINAL COORDINATE REPORTING
# ==========================================

def report_object_positions(
    localization,
    object_positions
):

    print("\n--- Workspace Object Positions ---")

    if not localization["valid"]:

        print("Localization unavailable.")
        print("Reason:", localization.get("reason"))
        return

    print(
        "Detected marker IDs:",
        localization["marker_ids"]
    )

    print(
        "RANSAC inliers:",
        localization["inlier_count"]
    )

    print(
        "Mean reprojection error:",
        round(localization["mean_error_cm"], 3),
        "cm"
    )

    for object_id, data in object_positions.items():

        position = data.get("position_cm")

        if position is not None:

            x, y = position

            print(
                f"{object_id}: "
                f"X = {x:.2f} cm, "
                f"Y = {y:.2f} cm"
            )

        else:

            print(
                f"{object_id}: Position unavailable "
                f"(status: {data.get('status')})"
            )


# ==========================================
# 7. MAIN PROGRAM
# ==========================================

def main():

    detector = initialize_aruco_detector()

    cap = cv2.VideoCapture(
        CAMERA_ID,
        cv2.CAP_V4L2
    )

    if not cap.isOpened():

        raise RuntimeError(
            "Could not open camera."
        )

    cap.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        FRAME_WIDTH
    )

    cap.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        FRAME_HEIGHT
    )

    frame_count = 0
    start_time = time.time()

    # Terminal reporting interval
    last_report_time = 0
    REPORT_INTERVAL = 1.0
    dry_run_started = False

    goals_valid, invalid_goals = validate_goal_state(goal_state)
    if not goals_valid:
        raise ValueError(
            f"Invalid goal positions: {invalid_goals}"
        )


    print("Unified workspace perception started.")
    print("ArUco + Colour segmentation + Workspace localization active.")
    print("Press Q to stop.")

    try:

        while True:

            ret, frame = cap.read()

            if not ret:

                print("Camera frame capture failed.")
                break

            frame_count += 1

            # ----------------------------------
            # A. PERCEPTION
            # ----------------------------------

            results, masks = process_frame(
                frame,
                detector
            )

            # ----------------------------------
            # B. WORKSPACE LOCALIZATION
            # ----------------------------------

            localization = estimate_homography(
                results["markers"]
            )

            if localization["valid"]:
                object_positions = localize_objects(
                    results["objects"],
                    localization["homography"]
                )

            else:
                object_positions = {}

            # ----------------------------------
            # B2. CURRENT STATE GENERATION
            # ----------------------------------

            current_state, object_status = build_current_state(
                object_positions,
                homography_valid=localization["valid"]
                )

            # ----------------------------------
            # B3. LIVE GOAL-STATE PLANNING
            # ----------------------------------

            state_valid, missing_objects = validate_current_state(
                current_state
            )

            if state_valid:
                live_tasks = generate_tasks(
                    current_state,
                    goal_state,
                    TEST_TOLERANCE
                )

            else:
                live_tasks = []


            # ----------------------------------
            # C. TERMINAL COORDINATE REPORTING
            # ----------------------------------

            current_time = time.time()

            if (
                current_time - last_report_time
                >= REPORT_INTERVAL
            ):

                report_object_positions(
                    localization,
                    object_positions
                )

                print("\n--- Planner Current State ---")
                print(current_state)

                print("\n--- Planner Object Status ---")
                print(object_status)

                print("\n--- Live Planning Status ---")

                if not state_valid:
                    print("Planning unavailable.")
                    print("Objects requiring valid localization:", missing_objects)

                else:
                    print("Planning input: VALID")
                    print("Generated tasks:", len(live_tasks))

                    for index, task in enumerate(live_tasks, start=1):

                        print(
                            f"TASK {index}: "
                            f"{task['object_id']} | "
                            f"Start: {task['start_position']} | "
                            f"Goal: {task['target_position']}"
                        )

                    if not live_tasks:
                        print("All objects are within the temporary goal tolerance.")

                last_report_time = current_time

            # ----------------------------------
            # D. VISUALIZATION
            # ----------------------------------

            display = draw_results(
                frame,
                results
            )

            # Detected marker IDs
            visible_ids = sorted(
                results["markers"].keys()
            )

            cv2.putText(
                display,
                f"Markers: {visible_ids}",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 0),
                1
            )

            # Object detection status
            for index, (object_id, data) in enumerate(
                results["objects"].items()
            ):

                status_text = (
                    f"{object_id}: {data['status']}"
                )

                cv2.putText(
                    display,
                    status_text,
                    (10, 50 + index * 22),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )

            # ----------------------------------
            # E. LOCALIZATION STATUS
            # ----------------------------------

            if localization["valid"]:

                localization_text = (
                    f"Localization: VALID | "
                    f"Markers: {localization['inlier_count']} | "
                    f"Error: {localization['mean_error_cm']:.2f} cm"
                )

                cv2.putText(
                    display,
                    localization_text,
                    (10, 125),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.42,
                    (0, 255, 0),
                    1
                )

                # Display object workspace coordinates
                for index, (object_id, data) in enumerate(
                    object_positions.items()
                ):

                    position = data["position_cm"]

                    if position is not None:

                        position_text = (
                            f"{object_id}: "
                            f"X={position[0]:.1f}, "
                            f"Y={position[1]:.1f} cm"
                        )

                    else:

                        position_text = (
                            f"{object_id}: Position unavailable"
                        )

                    cv2.putText(
                        display,
                        position_text,
                        (10, 150 + index * 22),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.45,
                        (0, 255, 255),
                        1
                    )

            else:

                cv2.putText(
                    display,
                    "Localization: UNAVAILABLE",
                    (10, 125),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 255),
                    1
                )

                cv2.putText(
                    display,
                    localization["reason"],
                    (10, 150),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    (0, 0, 255),
                    1
                )

            # ----------------------------------
            # F. FPS
            # ----------------------------------

            elapsed = time.time() - start_time

            fps = (
                frame_count / elapsed
                if elapsed > 0 else 0
            )

            cv2.putText(
                display,
                f"FPS: {fps:.1f}",
                (10, 225),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            # ----------------------------------
            # G. DISPLAY
            # ----------------------------------

            cv2.imshow(
                "Unified Workspace Perception",
                display
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            elif key == ord("p"):
                if dry_run_started:
                    print("[INFO] Dry-run already executed.")

                elif not state_valid:
                    print("[WARNING] Cannot start dry-run.")
                    print("[WARNING] Current perception state is invalid.")
                else:
                    print("\n[INFO] Starting dry-run state machine.")

                    dry_run_started = True

                    run_planned_tasks(
                        current_state,
                        TEST_TOLERANCE
                    )

    finally:

        cap.release()
        cv2.destroyAllWindows()

        print("\nUnified perception stopped.")
        print("Total frames:", frame_count)

        elapsed = time.time() - start_time

        if elapsed > 0:

            print(
                "Average FPS:",
                round(frame_count / elapsed, 2)
            )


if __name__ == "__main__":
    main()
