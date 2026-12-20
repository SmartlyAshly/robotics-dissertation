
import cv2
import numpy as np
import os

# ============================================================
# 1. CONFIGURATION
# ============================================================

IMAGE_PATH = "perception/new_workspace/workspace_objects.jpg"

MIN_CONTOUR_AREA = 50

# Workspace polygon coordinates (640 x 480 image)
# Order: Top-left, Top-right, Bottom-right, Bottom-left

WORKSPACE_POLYGON = np.array([
    [340, 44],    # Top-left
    [618, 102],   # Top-right
    [603, 451],   # Bottom-right
    [4, 207]      # Bottom-left
], dtype=np.int32)


# ============================================================
# 2. HSV COLOUR RANGES
# ============================================================

# Red (two ranges because red wraps around HSV hue)
RED_LOWER1 = np.array([0, 100, 50])
RED_UPPER1 = np.array([10, 255, 255])

RED_LOWER2 = np.array([170, 100, 50])
RED_UPPER2 = np.array([179, 255, 255])

# Blue
BLUE_LOWER = np.array([95, 70, 40])
BLUE_UPPER = np.array([130, 255, 255])

# Green
GREEN_LOWER = np.array([35, 70, 30])
GREEN_UPPER = np.array([90, 255, 255])


# ============================================================
# 3. COLOUR MASK GENERATION
# ============================================================

def create_colour_mask(hsv_image, colour):

    if colour == "Red":

        mask1 = cv2.inRange(
            hsv_image, RED_LOWER1, RED_UPPER1
        )

        mask2 = cv2.inRange(
            hsv_image, RED_LOWER2, RED_UPPER2
        )

        mask = cv2.bitwise_or(mask1, mask2)

    elif colour == "Blue":

        mask = cv2.inRange(
            hsv_image, BLUE_LOWER, BLUE_UPPER
        )

    elif colour == "Green":

        mask = cv2.inRange(
            hsv_image, GREEN_LOWER, GREEN_UPPER
        )

    else:
        raise ValueError("Unsupported colour: " + colour)

    return mask


# ============================================================
# 4. WORKSPACE ROI MASK
# ============================================================

def create_workspace_mask(image_shape, polygon):

    height, width = image_shape[:2]

    workspace_mask = np.zeros(
        (height, width),
        dtype=np.uint8
    )

    cv2.fillPoly(
        workspace_mask,
        [polygon],
        255
    )

    return workspace_mask


def apply_workspace_roi(mask, workspace_mask):

    return cv2.bitwise_and(
        mask,
        workspace_mask
    )


# ============================================================
# 5. NOISE REMOVAL
# ============================================================

def clean_mask(mask):

    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (3, 3)
    )

    # Remove small isolated noise
    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    # Fill small gaps
    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    return mask


# ============================================================
# 6. CANDIDATE EXTRACTION
# ============================================================

def extract_candidates(mask):

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    candidates = []

    for contour in contours:

        area = cv2.contourArea(contour)

        if area < MIN_CONTOUR_AREA:
            continue

        x, y, w, h = cv2.boundingRect(contour)

        moments = cv2.moments(contour)

        if moments["m00"] == 0:
            continue

        cx = int(moments["m10"] / moments["m00"])
        cy = int(moments["m01"] / moments["m00"])

        candidate = {
            "centroid_px": (cx, cy),
            "bbox_px": (x, y, w, h),
            "area_px": round(float(area), 2)
        }

        candidates.append(candidate)

    # Sort by contour area, largest first.
    candidates.sort(
        key=lambda item: item["area_px"],
        reverse=True
    )

    return candidates


# ============================================================
# 7. STRUCTURED DETECTION RECORDS
# ============================================================

def build_detection_records(candidate_data):

    object_definitions = {
        "O1": "Red",
        "O2": "Blue",
        "O3": "Green"
    }

    results = {}

    for object_id, colour in object_definitions.items():

        candidates = candidate_data[colour]

        if len(candidates) == 0:

            status = "missing"

            centroid = None
            bbox = None
            area = None

        elif len(candidates) == 1:

            status = "detected"

            centroid = candidates[0]["centroid_px"]
            bbox = candidates[0]["bbox_px"]
            area = candidates[0]["area_px"]

        else:

            status = "ambiguous"

            centroid = None
            bbox = None
            area = None

        results[object_id] = {
            "colour": colour,
            "status": status,
            "centroid_px": centroid,
            "bbox_px": bbox,
            "area_px": area,
            "candidates": candidates
        }

    return results


# ============================================================
# 8. MAIN IMAGE PROCESSING FUNCTION
# ============================================================

def process_image(image, workspace_polygon=None):

    hsv_image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2HSV
    )

    # Create ROI mask
    if workspace_polygon is not None:

        workspace_mask = create_workspace_mask(
            image.shape,
            workspace_polygon
        )

    else:

        workspace_mask = np.ones(
            image.shape[:2],
            dtype=np.uint8
        ) * 255

    colours = ["Red", "Blue", "Green"]

    candidate_data = {}
    processed_masks = {}

    for colour in colours:

        mask = create_colour_mask(
            hsv_image,
            colour
        )

        # Restrict detection to workspace
        mask = apply_workspace_roi(
            mask,
            workspace_mask
        )

        mask = clean_mask(mask)

        candidates = extract_candidates(mask)

        candidate_data[colour] = candidates
        processed_masks[colour] = mask

    results = build_detection_records(
        candidate_data
    )

    return results, processed_masks


# ============================================================
# 9. DISPLAY RESULTS
# ============================================================

def print_detection_results(results):

    print("\n========== STRUCTURED DETECTION RESULTS ==========\n")

    for object_id, data in results.items():

        print("Object:", object_id)
        print("Colour:", data["colour"])
        print("Status:", data["status"])

        print(
            "Number of candidates:",
            len(data["candidates"])
        )

        if data["status"] == "detected":

            print("Centroid:", data["centroid_px"])
            print("Bounding box:", data["bbox_px"])
            print("Area:", data["area_px"])

        elif data["status"] == "ambiguous":

            print("Multiple candidates found.")
            print("Position not assigned.")

            for index, candidate in enumerate(
                data["candidates"], start=1
            ):

                print(
                    "Candidate",
                    index,
                    ":",
                    candidate
                )

        else:

            print("Object not detected.")

        print()


# ============================================================
# 10. MAIN PROGRAM
# ============================================================

if __name__ == "__main__":

    image = cv2.imread(IMAGE_PATH)

    if image is None:

        raise FileNotFoundError(
            "Could not load image: " + IMAGE_PATH
        )

    # Check that polygon coordinates fit the image
    height, width = image.shape[:2]

    if (
        np.any(WORKSPACE_POLYGON[:, 0] < 0)
        or np.any(WORKSPACE_POLYGON[:, 0] >= width)
        or np.any(WORKSPACE_POLYGON[:, 1] < 0)
        or np.any(WORKSPACE_POLYGON[:, 1] >= height)
    ):

        raise ValueError(
            "Workspace polygon coordinates are outside the image."
        )

    results, masks = process_image(
        image,
        workspace_polygon=WORKSPACE_POLYGON
    )

    print_detection_results(results)

    # Display workspace boundary
    display_image = image.copy()

    cv2.polylines(
        display_image,
        [WORKSPACE_POLYGON],
        True,
        (0, 255, 255),
        2
    )

    # Draw detected candidates
    colour_draw = {
        "Red": (0, 0, 255),
        "Blue": (255, 0, 0),
        "Green": (0, 255, 0)
    }

    for object_id, data in results.items():

        colour = colour_draw[data["colour"]]

        for candidate in data["candidates"]:

            x, y, w, h = candidate["bbox_px"]
            cx, cy = candidate["centroid_px"]

            cv2.rectangle(
                display_image,
                (x, y),
                (x + w, y + h),
                colour,
                2
            )

            cv2.circle(
                display_image,
                (cx, cy),
                4,
                colour,
                -1
            )

            cv2.putText(
                display_image,
                object_id,
                (x, max(y - 5, 15)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                colour,
                2
            )

    cv2.imshow(
        "Workspace and Object Detections",
        display_image
    )

    cv2.imshow("Red Mask", masks["Red"])
    cv2.imshow("Blue Mask", masks["Blue"])
    cv2.imshow("Green Mask", masks["Green"])

    cv2.waitKey(0)
    cv2.destroyAllWindows()
