
import cv2
import numpy as np

from perception.workspace_perception import (
    initialize_aruco_detector,
    detect_markers
)

from calibration.workspace_localizer import estimate_homography

from calibration.workspace_map import (
    WORKSPACE_WIDTH_CM,
    WORKSPACE_DEPTH_CM
)

camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

detector = initialize_aruco_detector()

workspace_corners = np.array([
    [[0.0, 0.0]],
    [[WORKSPACE_WIDTH_CM, 0.0]],
    [[WORKSPACE_WIDTH_CM, WORKSPACE_DEPTH_CM]],
    [[0.0, WORKSPACE_DEPTH_CM]]
], dtype=np.float32)

try:
    while True:
        ret, frame = camera.read()

        if not ret:
            print("Camera frame unavailable.")
            break

        markers = detect_markers(frame, detector)
        result = estimate_homography(markers)

        display = frame.copy()

        if result["valid"]:
            inverse_h = np.linalg.inv(
                result["homography"]
            )

            projected = cv2.perspectiveTransform(
                workspace_corners,
                inverse_h
            )

            polygon = np.round(
                projected.reshape(-1, 2)
            ).astype(np.int32)

            cv2.polylines(
                display,
                [polygon],
                True,
                (0, 255, 0),
                3
            )

            status = "Homography valid"
        else:
            status = "Homography invalid"

        cv2.putText(
            display,
            f"Markers: {list(markers.keys())}",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 255),
            2
        )

        cv2.putText(
            display,
            status,
            (10, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0) if result["valid"] else (0, 0, 255),
            2
        )

        cv2.imshow(
            "Projected Workspace Boundary",
            display
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
