
import cv2
import os
import sys
import time

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from perception.workspace_perception import (
    initialize_aruco_detector,
    process_frame
)

from calibration.workspace_localizer import (
    estimate_homography,
    localize_objects
)

from planning.perception_adapter import build_current_state


CAMERA_ID = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

MAX_FRAMES = 30
MAX_WAIT_SECONDS = 5.0

OBJECT_IDS = ("O1", "O2", "O3")


def observe_workspace(camera=None):
    """
    Acquire a workspace observation using multiple fresh frames.

    A complete observation is accepted only when:
        1. Workspace localization is valid.
        2. All three objects are uniquely detected.
        3. All three objects have valid workspace coordinates.

    If a complete observation cannot be obtained within the
    acquisition limits, valid partial object detections are
    preserved, provided the last homography is valid.

    Coordinates from invalid homographies are never used.
    Old coordinates are never reused.
    """

    owns_camera = camera is None

    if owns_camera:
        camera = cv2.VideoCapture(
            CAMERA_ID,
            cv2.CAP_V4L2
        )

        if not camera.isOpened():
            camera.release()

            return {
                "valid": False,
                "homography_valid": False,
                "current_state": {},
                "object_status": {},
                "localized_objects": {},
                "localization": None,
                "reason": "Camera could not be opened."
            }

        camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            FRAME_WIDTH
        )

        camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            FRAME_HEIGHT
        )

    last_localization = None
    last_localized_objects = {}
    last_object_status = {}

    last_reason = "No valid observation was obtained."

    try:
        detector = initialize_aruco_detector()

        start_time = time.monotonic()

        for frame_number in range(1, MAX_FRAMES + 1):

            if time.monotonic() - start_time >= MAX_WAIT_SECONDS:
                break

            success, frame = camera.read()

            if not success or frame is None:
                last_reason = "Camera frame could not be captured."
                continue

            # 1. Process the fresh camera frame.
            perception, _ = process_frame(
                frame,
                detector
            )

            # 2. Estimate workspace localization.
            localization = estimate_homography(
                perception["markers"]
            )

            last_localization = localization

            # 3. If homography is invalid, discard coordinates.
            if not localization["valid"]:

                last_localized_objects = {}

                _, last_object_status = build_current_state(
                    {},
                    False
                )

                last_reason = localization["reason"]
                continue

            # 4. Localize individually detected objects.
            localized_objects = localize_objects(
                perception["objects"],
                localization["homography"]
            )

            # 5. Convert valid object positions into current state.
            current_state, object_status = build_current_state(
                localized_objects,
                True
            )

            last_localized_objects = localized_objects
            last_object_status = object_status

            # 6. Accept only a complete three-object observation.
            if (
                len(current_state) == 3
                and all(
                    object_status.get(object_id) == "localized"
                    for object_id in OBJECT_IDS
                )
            ):
                return {
                    "valid": True,
                    "homography_valid": True,
                    "current_state": current_state,
                    "object_status": object_status,
                    "localized_objects": localized_objects,
                    "localization": localization,
                    "reason": (
                        f"Observation successful on frame "
                        f"{frame_number}."
                    )
                }

            last_reason = (
                "One or more objects are missing, ambiguous, "
                "or invalid."
            )

        # 7. Acquisition limit reached.
        # Preserve partial detections only if the last homography
        # is valid. Never return stale or invalid coordinates.

        homography_valid = (
            last_localization is not None
            and last_localization.get("valid", False)
        )

        if homography_valid:

            partial_current_state, partial_object_status = (
                build_current_state(
                    last_localized_objects,
                    True
                )
            )

        else:

            partial_current_state, partial_object_status = (
                build_current_state(
                    {},
                    False
                )
            )

        return {
            "valid": False,
            "homography_valid": homography_valid,
            "current_state": partial_current_state,
            "object_status": partial_object_status,
            "localized_objects": last_localized_objects,
            "localization": last_localization,
            "reason": (
                f"Observation failed after checking up to "
                f"{MAX_FRAMES} frames or reaching the "
                f"{MAX_WAIT_SECONDS}-second timeout. "
                f"Last issue: {last_reason}"
            )
        }

    finally:
        if owns_camera:
            camera.release()
