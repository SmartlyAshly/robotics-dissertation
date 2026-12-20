
import cv2
import numpy as np

from workspace_map import MARKER_MAP_CM


# ============================================================
# CONFIGURATION
# ============================================================

MARKER_SIZE_CM = 5.0

# Two markers provide eight corner correspondences.
MIN_MARKERS = 2
MIN_CORRESPONDENCES = 8

# RANSAC threshold is measured in workspace centimetres.
RANSAC_THRESHOLD_CM = 2.0


# ============================================================
# MARKER CORNER MAPPING
# ============================================================

def get_marker_workspace_corners(marker_id):
    """
    Calculate the four physical workspace corners of a marker.

    Assumption:
    All printed markers have the same physical orientation.

    Canonical ArUco corner order:
    0 = top-left
    1 = top-right
    2 = bottom-right
    3 = bottom-left

    Workspace:
    X increases left to right.
    Y increases near to far.

    The marker's top edge is assumed to face positive Y.
    """

    center_x, center_y = MARKER_MAP_CM[marker_id]

    half_size = MARKER_SIZE_CM / 2.0

    offsets = np.array([
        [-half_size,  half_size],
        [ half_size,  half_size],
        [ half_size, -half_size],
        [-half_size, -half_size]
    ], dtype=np.float32)

    center = np.array(
        [center_x, center_y],
        dtype=np.float32
    )

    return offsets + center


# ============================================================
# COLLECT IMAGE-TO-WORKSPACE CORRESPONDENCES
# ============================================================

def collect_correspondences(marker_results):
    """
    Collect corresponding image and physical workspace corners
    from all detected and mapped ArUco markers.

    Returns:
        image_points
        workspace_points
        marker_ids

    Returns None if insufficient correspondences are available.
    """

    image_points = []
    workspace_points = []
    marker_ids = []

    for marker_id, marker_data in marker_results.items():

        if marker_id not in MARKER_MAP_CM:
            continue

        if "corners_px" not in marker_data:
            continue

        corners = np.asarray(
            marker_data["corners_px"],
            dtype=np.float32
        ).reshape(4, 2)

        physical_corners = get_marker_workspace_corners(
            marker_id
        )

        image_points.extend(corners)
        workspace_points.extend(physical_corners)

        marker_ids.append(marker_id)

    if len(marker_ids) < MIN_MARKERS:
        return None

    image_points = np.asarray(
        image_points,
        dtype=np.float32
    )

    workspace_points = np.asarray(
        workspace_points,
        dtype=np.float32
    )

    if len(image_points) < MIN_CORRESPONDENCES:
        return None

    return image_points, workspace_points, marker_ids


# ============================================================
# HOMOGRAPHY ESTIMATION
# ============================================================

def estimate_homography(marker_results):
    """
    Estimate a homography mapping camera image coordinates
    to physical workspace coordinates.

    Uses ArUco marker corners and RANSAC.

    Returns:
        valid
        homography
        marker_ids
        inlier_count
        mean_error_cm
        max_error_cm
        reason
    """

    correspondence_data = collect_correspondences(
        marker_results
    )

    if correspondence_data is None:

        return {
            "valid": False,
            "homography": None,
            "marker_ids": [],
            "inlier_count": 0,
            "mean_error_cm": None,
            "max_error_cm": None,
            "reason": "Insufficient marker correspondences"
        }

    image_points, workspace_points, marker_ids = (
        correspondence_data
    )

    # Check that image points are not collinear.
    centered_points = (
        image_points - np.mean(image_points, axis=0)
    )

    if np.linalg.matrix_rank(centered_points) < 2:

        return {
            "valid": False,
            "homography": None,
            "marker_ids": marker_ids,
            "inlier_count": 0,
            "mean_error_cm": None,
            "max_error_cm": None,
            "reason": "Marker points are geometrically degenerate"
        }

    homography, mask = cv2.findHomography(
        image_points,
        workspace_points,
        cv2.RANSAC,
        RANSAC_THRESHOLD_CM
    )

    if homography is None or mask is None:

        return {
            "valid": False,
            "homography": None,
            "marker_ids": marker_ids,
            "inlier_count": 0,
            "mean_error_cm": None,
            "max_error_cm": None,
            "reason": "Homography estimation failed"
        }

    inlier_mask = mask.ravel().astype(bool)

    inlier_count = int(np.sum(inlier_mask))

    if inlier_count < MIN_CORRESPONDENCES:

        return {
            "valid": False,
            "homography": None,
            "marker_ids": marker_ids,
            "inlier_count": inlier_count,
            "mean_error_cm": None,
            "max_error_cm": None,
            "reason": "Insufficient RANSAC inliers"
        }

    # Reproject image points into workspace coordinates.
    projected_points = cv2.perspectiveTransform(
        image_points.reshape(-1, 1, 2),
        homography
    ).reshape(-1, 2)

    errors = np.linalg.norm(
        projected_points[inlier_mask]
        - workspace_points[inlier_mask],
        axis=1
    )

    mean_error = float(np.mean(errors))
    max_error = float(np.max(errors))

    return {
        "valid": True,
        "homography": homography,
        "marker_ids": marker_ids,
        "inlier_count": inlier_count,
        "mean_error_cm": mean_error,
        "max_error_cm": max_error,
        "reason": None
    }


# ============================================================
# PIXEL TO WORKSPACE CONVERSION
# ============================================================

def pixel_to_workspace(pixel_point, homography):
    """
    Convert a camera pixel coordinate into workspace coordinates.

    Input:
        pixel_point = (x_pixel, y_pixel)
        homography = estimated image-to-workspace matrix

    Output:
        (x_cm, y_cm)
    """

    point = np.asarray(
        pixel_point,
        dtype=np.float32
    ).reshape(1, 1, 2)

    transformed = cv2.perspectiveTransform(
        point,
        homography
    )

    x_cm, y_cm = transformed.reshape(2)

    return float(x_cm), float(y_cm)


# ============================================================
# OBJECT LOCALIZATION
# ============================================================

def localize_objects(object_results, homography):
    """
    Convert detected object centroids into workspace coordinates.

    An object receives a position only when:
        1. Its status is 'detected'.
        2. Exactly one candidate is available.

    Ambiguous and missing objects receive position_cm = None.

    The original object results are not modified.
    """

    localized_results = {}

    for object_id, object_data in object_results.items():

        localized_data = dict(object_data)

        localized_data["position_cm"] = None

        if object_data.get("status") != "detected":
            localized_results[object_id] = localized_data
            continue

        candidates = object_data.get("candidates", [])

        if len(candidates) != 1:
            localized_results[object_id] = localized_data
            continue

        candidate = candidates[0]

        # Support common centroid field names.
        centroid = candidate.get(
            "centroid_px",
            candidate.get(
                "centroid",
                candidate.get("center_px")
            )
        )

        if centroid is None:
            localized_results[object_id] = localized_data
            continue

        position = pixel_to_workspace(
            centroid,
            homography
        )

        localized_data["position_cm"] = position

        localized_results[object_id] = localized_data

    return localized_results


# ============================================================
# SYNTHETIC LOCALIZATION TEST
# ============================================================

def run_simulation_test():
    """
    Test the localization mathematics using synthetic data.

    This tests the software transformation, not physical
    camera accuracy or real-world marker placement.
    """

    print("\nC28 - Synthetic localization test")

    # Known workspace-to-image transformation.
    workspace_to_image = np.array([
        [8.0, 0.5, 120.0],
        [0.3, -7.0, 650.0],
        [0.001, 0.002, 1.0]
    ], dtype=np.float64)

    image_to_workspace = np.linalg.inv(
        workspace_to_image
    )

    synthetic_markers = {}

    # Generate synthetic image corners for all mapped markers.
    for marker_id in MARKER_MAP_CM:

        physical_corners = get_marker_workspace_corners(
            marker_id
        )

        image_corners = cv2.perspectiveTransform(
            physical_corners.reshape(-1, 1, 2),
            workspace_to_image
        ).reshape(4, 2)

        center = MARKER_MAP_CM[marker_id]

        synthetic_markers[marker_id] = {
            "center_px": (0.0, 0.0),
            "corners_px": image_corners.tolist()
        }

    # Estimate image-to-workspace homography.
    result = estimate_homography(
        synthetic_markers
    )

    if not result["valid"]:

        print("SYNTHETIC TEST FAILED")
        print("Reason:", result["reason"])
        return False

    print("Detected marker IDs:", result["marker_ids"])
    print("Inlier count:", result["inlier_count"])

    print(
        "Mean reprojection error:",
        round(result["mean_error_cm"], 6),
        "cm"
    )

    # Test a known object position.
    expected_position = (30.0, 40.0)

    expected_pixel = cv2.perspectiveTransform(
        np.array(
            [[expected_position]],
            dtype=np.float32
        ),
        workspace_to_image
    ).reshape(2)

    recovered_position = pixel_to_workspace(
        expected_pixel,
        result["homography"]
    )

    error = np.linalg.norm(
        np.array(expected_position)
        - np.array(recovered_position)
    )

    print("Expected object position:", expected_position)

    print(
        "Recovered object position:",
        tuple(round(v, 4) for v in recovered_position)
    )

    print(
        "Position calculation error:",
        round(float(error), 6),
        "cm"
    )

    if error < 0.01:

        print("SYNTHETIC TEST PASSED")
        return True

    print("SYNTHETIC TEST FAILED")
    return False


# ============================================================
# DIRECT EXECUTION
# ============================================================

if __name__ == "__main__":
    run_simulation_test()
