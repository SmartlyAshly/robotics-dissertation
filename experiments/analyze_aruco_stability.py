
import csv
import math
from collections import defaultdict

CSV_PATH = "experiments/aruco_detection_log_test02.csv"

# Store coordinates and frame numbers for each marker
marker_data = defaultdict(list)

with open(CSV_PATH, newline="") as file:

    reader = csv.DictReader(file)

    for row in reader:

        if row["visible"] == "1":

            marker_id = int(row["marker_id"])
            frame = int(row["frame_number"])

            x = float(row["center_x"])
            y = float(row["center_y"])

            marker_data[marker_id].append(
                (frame, x, y)
            )

print("\n----- ARUCO STABILITY ANALYSIS -----")

for marker_id in range(8):

    observations = marker_data[marker_id]

    if not observations:
        print(f"\nID {marker_id}: No detections")
        continue

    xs = [item[1] for item in observations]
    ys = [item[2] for item in observations]

    # Mean coordinates
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)

    # Population standard deviation
    std_x = math.sqrt(
        sum((x - mean_x) ** 2 for x in xs) / len(xs)
    )

    std_y = math.sqrt(
        sum((y - mean_y) ** 2 for y in ys) / len(ys)
    )

    # Maximum radial deviation from mean
    max_deviation = max(
        math.sqrt(
            (x - mean_x) ** 2 +
            (y - mean_y) ** 2
        )
        for x, y in zip(xs, ys)
    )

    # Detection interruption analysis
    frames = sorted(item[0] for item in observations)

    interruptions = sum(
        frames[i] - frames[i - 1] > 1
        for i in range(1, len(frames))
    )

    # Longest consecutive detection sequence
    longest_run = 1
    current_run = 1

    for i in range(1, len(frames)):

        if frames[i] == frames[i - 1] + 1:
            current_run += 1
        else:
            longest_run = max(longest_run, current_run)
            current_run = 1

    longest_run = max(longest_run, current_run)

    print(f"\nMarker ID: {marker_id}")
    print("Observations:", len(observations))

    print(
        f"Mean centre: "
        f"({mean_x:.2f}, {mean_y:.2f})"
    )

    print(
        f"Standard deviation X: {std_x:.2f} pixels"
    )

    print(
        f"Standard deviation Y: {std_y:.2f} pixels"
    )

    print(
        f"Maximum radial deviation: "
        f"{max_deviation:.2f} pixels"
    )

    print("Detection interruptions:", interruptions)
    print("Longest continuous detection:", longest_run, "frames")

print("\nAnalysis complete.")
