
import csv
from collections import defaultdict

CSV_FILE = "experiments/aruco_detection_log_far_test01.csv"

EXPECTED_IDS = {0, 1, 4}

frames = defaultdict(set)
unexpected_ids = set()

with open(CSV_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        frame_number = int(row["frame_number"])

        if row["visible"] != "1":
            continue

        if not row["marker_id"]:
            continue

        marker_id = int(row["marker_id"])

        if marker_id in EXPECTED_IDS:
            frames[frame_number].add(marker_id)
        else:
            unexpected_ids.add(marker_id)

total_frames = max(frames.keys()) if frames else 0

# Include frames with no detections in the denominator.
# Frame numbering is assumed to begin at 1.
marker_counts = {marker_id: 0 for marker_id in EXPECTED_IDS}
at_least_two = 0
all_three = 0

longest = {
    0: 0,
    1: 0,
    4: 0,
    "at_least_two": 0,
    "all_three": 0
}

current = {
    0: 0,
    1: 0,
    4: 0,
    "at_least_two": 0,
    "all_three": 0
}

for frame_number in range(1, total_frames + 1):
    detected = frames.get(frame_number, set())

    for marker_id in EXPECTED_IDS:
        if marker_id in detected:
            marker_counts[marker_id] += 1
            current[marker_id] += 1
        else:
            current[marker_id] = 0

        longest[marker_id] = max(
            longest[marker_id], current[marker_id]
        )

    if len(detected) >= 2:
        at_least_two += 1
        current["at_least_two"] += 1
    else:
        current["at_least_two"] = 0

    if len(detected) == 3:
        all_three += 1
        current["all_three"] += 1
    else:
        current["all_three"] = 0

    longest["at_least_two"] = max(
        longest["at_least_two"],
        current["at_least_two"]
    )

    longest["all_three"] = max(
        longest["all_three"],
        current["all_three"]
    )

print("\n----- FAR-SIDE MARKER ANALYSIS -----")
print("Total frames:", total_frames)

for marker_id in sorted(EXPECTED_IDS):
    percentage = marker_counts[marker_id] / total_frames * 100

    print(
        f"ID {marker_id}: "
        f"{marker_counts[marker_id]} frames | "
        f"{percentage:.2f}% visibility | "
        f"Longest sequence: {longest[marker_id]} frames"
    )

print("\nAt least 2 markers together:")
print(
    f"{at_least_two} frames | "
    f"{at_least_two / total_frames * 100:.2f}%"
)
print("Longest continuous sequence:",
      longest["at_least_two"], "frames")

print("\nAll 3 markers together:")
print(
    f"{all_three} frames | "
    f"{all_three / total_frames * 100:.2f}%"
)
print("Longest continuous sequence:",
      longest["all_three"], "frames")

print("\nUnexpected marker IDs:", sorted(unexpected_ids))
print("\nAnalysis complete.")
