
import cv2

from perception.workspace_perception import (
    initialize_aruco_detector,
    detect_markers
)

from calibration.workspace_localizer import estimate_homography

camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

detector = initialize_aruco_detector()

try:
    for frame_number in range(30):

        ret, frame = camera.read()

        if not ret:
            print("Frame capture failed.")
            continue

        markers = detect_markers(frame, detector)

        result = estimate_homography(markers)

        print(
            f"Frame {frame_number + 1}: "
            f"IDs={list(markers.keys())}, "
            f"Valid={result['valid']}, "
            f"Inliers={result['inlier_count']}, "
            f"Reason={result['reason']}"
        )

finally:
    camera.release()
