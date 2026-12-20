
import csv
from collections import Counter

CSV_PATH = "experiments/aruco_detection_log_test02.csv"

frame_ids = set()
marker_counts = Counter()
empty_frames = set()
detections_per_frame = Counter()

with open(CSV_PATH, newline="") as file:

    reader = csv.DictReader(file)

    for row in reader:

        frame = int(row["frame_number"])
        frame_ids.add(frame)

        if row["visible"] == "1":

            marker_id = int(row["marker_id"])

            marker_counts[marker_id] += 1
            detections_per_frame[frame] += 1

        else:
            empty_frames.add(frame)

print("\n----- CSV VALIDATION -----")

print("Unique frames:", len(frame_ids))
print("Data rows:", sum(detections_per_frame.values()) + len(empty_frames))
print("Frames without detections:", len(empty_frames))
print("Frames with detections:", len(frame_ids - empty_frames))

print("\nMarker detection counts:")

for marker_id in range(8):
    print(
        f"ID {marker_id}: "
        f"{marker_counts[marker_id]}"
    )

print("\nMultiple-marker frames:")

multiple = sum(
    count > 1
    for count in detections_per_frame.values()
)

print("Frames containing multiple markers:", multiple)

print("\nValidation complete.")
