
import csv
import math
import os
from statistics import mean

from perception.workspace_observer import observe_workspace

REFERENCE = {
    "O1": (20.0, 30.0),
    "O2": (40.0, 30.0),
    "O3": (30.0, 30.0),
}

TRIALS = 5
OUTPUT_FILE = "view_localization_results.csv"


def main():
    view = input("Enter camera view (near/far): ").strip().lower()

    if view not in ("near", "far"):
        print("Invalid view. Enter near or far.")
        return

    results = {obj: [] for obj in REFERENCE}

    print(f"\nStarting {TRIALS} observations from {view}-side view.")
    print("Keep the camera, workspace and objects stationary.\n")

    for trial in range(TRIALS):
        print(f"Observation {trial + 1}/{TRIALS}...")

        try:
            result = observe_workspace()

            localization = result.get("localization", {})

            print(
                f"  Homography valid: {localization.get('valid')}, "
                f"Markers: {localization.get('marker_ids')}"
            )

            objects = result.get("localized_objects", {})

            for obj in REFERENCE:
                data = objects.get(obj, {})
                position = data.get("position_cm")

                if (
                    data.get("status") in ("localized", "detected")
                    and position is not None
                ):
                    x, y = float(position[0]), float(position[1])
                    results[obj].append((x, y))
                    print(f"  {obj}: ({x:.2f}, {y:.2f}) cm")
                else:
                    print(f"  {obj}: unavailable ({data.get('status')})")

        except Exception as error:
            print(f"  Observation error: {error}")

        print()

    file_exists = os.path.exists(OUTPUT_FILE)

    with open(OUTPUT_FILE, "a", newline="") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "view", "object", "trial",
                "estimated_x_cm", "estimated_y_cm"
            ])

        for obj, samples in results.items():
            for trial, (x, y) in enumerate(samples, start=1):
                writer.writerow([view, obj, trial, x, y])

    print("\n========== SUMMARY ==========")

    for obj, samples in results.items():
        if not samples:
            print(f"\n{obj}: No valid measurements")
            continue

        avg_x = mean(p[0] for p in samples)
        avg_y = mean(p[1] for p in samples)

        ref_x, ref_y = REFERENCE[obj]
        error = math.hypot(avg_x - ref_x, avg_y - ref_y)

        print(f"\n{obj}:")
        print(f"  Valid samples: {len(samples)}/{TRIALS}")
        print(f"  Average estimate: ({avg_x:.2f}, {avg_y:.2f}) cm")
        print(f"  Reference:        ({ref_x:.2f}, {ref_y:.2f}) cm")
        print(f"  Position error:   {error:.2f} cm")

    print(f"\nResults saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
