
import cv2
import csv
import time

from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ---------------------------------
# 1. INITIALIZATION
# ---------------------------------

CAMERA_ID = 0
EXPECTED_IDS = set(range(8))

# CSV output location
PROJECT_DIR = Path(__file__).resolve().parents[1]
LOG_DIR = PROJECT_DIR / "experiments"
LOG_DIR.mkdir(parents=True, exist_ok=True)

CSV_PATH = LOG_DIR / "aruco_detection_log.csv"

# Camera
cap = cv2.VideoCapture(CAMERA_ID, cv2.CAP_V4L2)

if not cap.isOpened():
    raise RuntimeError("Could not open camera.")

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# ArUco detector
aruco = cv2.aruco

dictionary = aruco.getPredefinedDictionary(
    aruco.DICT_4X4_50
)

parameters = aruco.DetectorParameters()

# Modified adaptive thresholding
parameters.adaptiveThreshWinSizeMin = 3
parameters.adaptiveThreshWinSizeMax = 35
parameters.adaptiveThreshWinSizeStep = 4
parameters.adaptiveThreshConstant = 7

# Subpixel corner refinement
parameters.cornerRefinementMethod = (
    aruco.CORNER_REFINE_SUBPIX
)

parameters.cornerRefinementWinSize = 5
parameters.cornerRefinementMaxIterations = 30
parameters.cornerRefinementMinAccuracy = 0.1

detector = aruco.ArucoDetector(
    dictionary, parameters
)

# Statistics
detection_counts = defaultdict(int)
frame_count = 0
start_time = time.time()

print("ArUco tracker with CSV logging started.")
print("CSV file:", CSV_PATH)
print("Press Q to stop.")

# ---------------------------------
# 2. CSV FILE
# ---------------------------------

csv_file = open(
    CSV_PATH,
    mode="w",
    newline="",
    encoding="utf-8"
)

csv_writer = csv.writer(csv_file)

csv_writer.writerow([
    "timestamp",
    "frame_number",
    "marker_id",
    "center_x",
    "center_y",
    "visible"
])

# ---------------------------------
# 3. LIVE DETECTION LOOP
# ---------------------------------

try:

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Frame capture failed.")
            break

        frame_count += 1

        corners, ids, rejected = detector.detectMarkers(frame)

        visible_ids = set()

        timestamp = datetime.now().isoformat(
            timespec="milliseconds"
        )

        frame_rows = []

        # Process detected markers
        if ids is not None:

            ids = ids.flatten()

            for marker_corners, marker_id in zip(corners, ids):

                marker_id = int(marker_id)
                visible_ids.add(marker_id)

                detection_counts[marker_id] += 1

                points = marker_corners.reshape(4, 2)

                center_x = int(points[:, 0].mean())
                center_y = int(points[:, 1].mean())

                # Draw boundary
                cv2.polylines(
                    frame,
                    [points.astype(int)],
                    True,
                    (0, 255, 0),
                    2
                )

                # Draw centre
                cv2.circle(
                    frame,
                    (center_x, center_y),
                    5,
                    (0, 0, 255),
                    -1
                )

                # Display marker information
                label = (
                    f"ID {marker_id}: "
                    f"({center_x}, {center_y})"
                )

                cv2.putText(
                    frame,
                    label,
                    (center_x + 8, center_y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    (0, 255, 0),
                    1
                )

                # Prepare CSV row
                frame_rows.append([
                    timestamp,
                    frame_count,
                    marker_id,
                    center_x,
                    center_y,
                    1
                ])

        # Record frames with no detected markers
        if not frame_rows:

            frame_rows.append([
                timestamp,
                frame_count,
                "",
                "",
                "",
                0
            ])

        # Write all rows for this frame
        csv_writer.writerows(frame_rows)

        # Periodically save buffered data
        if frame_count % 30 == 0:
            csv_file.flush()

        # ---------------------------------
        # 4. DISPLAY STATUS
        # ---------------------------------

        visible_text = ", ".join(
            str(i) for i in sorted(visible_ids)
        )

        missing_ids = EXPECTED_IDS - visible_ids

        elapsed = time.time() - start_time

        fps = (
            frame_count / elapsed
            if elapsed > 0 else 0
        )

        cv2.putText(
            frame,
            f"Visible: {visible_text or 'None'}",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Missing: {sorted(missing_ids)}",
            (10, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 165, 255),
            1
        )

        cv2.putText(
            frame,
            f"FPS: {fps:.1f}",
            (10, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

        cv2.imshow("ArUco Tracker - CSV Logging", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    # ---------------------------------
    # 5. CLEANUP
    # ---------------------------------

    csv_file.close()
    cap.release()
    cv2.destroyAllWindows()

    elapsed = time.time() - start_time

    print("\n----- DETECTION REPORT -----")

    print("Total frames:", frame_count)

    if elapsed > 0:
        print("Average FPS:", round(frame_count / elapsed, 2))

    for marker_id in sorted(EXPECTED_IDS):

        count = detection_counts[marker_id]

        percentage = (
            count / frame_count * 100
            if frame_count > 0 else 0
        )

        print(
            f"ID {marker_id}: "
            f"{count} frames | "
            f"{percentage:.1f}% visibility"
        )

    print("\nCSV saved to:", CSV_PATH)
    print("Tracker stopped.")
