
import cv2
import numpy as np

# ============================================================
# 1. CAMERA CONFIGURATION
# ============================================================

CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# ============================================================
# 2. ARUCO CONFIGURATION
# ============================================================

# Must match the dictionary used to print the markers
ARUCO_DICTIONARY = cv2.aruco.DICT_4X4_50

dictionary = cv2.aruco.getPredefinedDictionary(
    ARUCO_DICTIONARY
)

parameters = cv2.aruco.DetectorParameters()

detector = cv2.aruco.ArucoDetector(
    dictionary,
    parameters
)

EXPECTED_IDS = set(range(8))


# ============================================================
# 3. CAMERA INITIALIZATION
# ============================================================

cap = cv2.VideoCapture(
    CAMERA_INDEX,
    cv2.CAP_V4L2
)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cap.isOpened():
    raise RuntimeError("Could not open USB camera.")


# ============================================================
# 4. MARKER DETECTION
# ============================================================

last_detected_ids = None

print("ArUco detection started.")
print("Move the camera to the observation position.")
print("Press Q to quit.")


try:

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Camera frame acquisition failed.")
            break

        # Detect markers
        corners, ids, rejected = detector.detectMarkers(frame)

        display = frame.copy()

        detected_ids = set()

        if ids is not None:

            detected_ids = set(ids.flatten().tolist())

            # Draw detected marker boundaries and IDs
            cv2.aruco.drawDetectedMarkers(
                display,
                corners,
                ids
            )

            # Calculate marker centre coordinates
            for i, marker_id in enumerate(ids.flatten()):

                marker_corners = corners[i][0]

                centre = np.mean(
                    marker_corners,
                    axis=0
                )

                cx, cy = centre

                print_position = (
                    int(round(cx)),
                    int(round(cy))
                )

                cv2.circle(
                    display,
                    print_position,
                    4,
                    (0, 255, 0),
                    -1
                )

                cv2.putText(
                    display,
                    f"ID {marker_id}",
                    (print_position[0] + 5,
                     print_position[1] - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2
                )

        # Print only when the visible ID set changes
        if detected_ids != last_detected_ids:

            print("\n------------------------------")
            print("Visible marker IDs:", sorted(detected_ids))
            print("Number detected:", len(detected_ids))

            missing_ids = EXPECTED_IDS - detected_ids

            print("Missing expected IDs:", sorted(missing_ids))

            if ids is not None:

                for i, marker_id in enumerate(ids.flatten()):

                    marker_corners = corners[i][0]

                    centre = np.mean(
                        marker_corners,
                        axis=0
                    )

                    print(
                        f"ID {marker_id}: "
                        f"centre = "
                        f"({centre[0]:.1f}, {centre[1]:.1f})"
                    )

            last_detected_ids = detected_ids.copy()

        # Display status
        cv2.putText(
            display,
            f"Markers detected: {len(detected_ids)}",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.imshow(
            "ArUco Marker Detection",
            display
        )

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:

    cap.release()
    cv2.destroyAllWindows()

    print("\nArUco detection stopped.")
