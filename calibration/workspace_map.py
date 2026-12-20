
"""
Workspace Configuration v1.0
Provisional physical marker map.

Coordinate system:
Origin: near-left corner
X: left to right (cm)
Y: near to far (cm)
"""

# Approximate assembled workspace dimensions
WORKSPACE_WIDTH_CM = 60.96
WORKSPACE_DEPTH_CM = 82.0

# Physical ArUco marker side length
MARKER_SIZE_CM = 5.0

# Marker centre coordinates: (X, Y), in centimetres.
# These are provisional measurements, not calibrated ground truth.
MARKER_MAP_CM = {
    0: (3.46, 78.74),
    1: (58.00, 78.74),
    2: (58.00, 3.26),
    3: (2.50, 2.50),
    4: (32.50, 79.00),
    5: (2.50, 45.00),
    6: (31.00, 2.50),
    7: (58.46, 36.00),
    8: (30.48, 20.32),
    9: (30.48, 60.96),
}


def validate_marker_map():
    """Check that marker centres and their physical squares
    lie within the provisional workspace boundaries.
    """

    half_size = MARKER_SIZE_CM / 2

    for marker_id, (x, y) in MARKER_MAP_CM.items():

        if not (
            half_size <= x <= WORKSPACE_WIDTH_CM - half_size
            and half_size <= y <= WORKSPACE_DEPTH_CM - half_size
        ):
            raise ValueError(
                f"Marker {marker_id} lies outside workspace boundaries."
            )

    return True


if __name__ == "__main__":
    print("Workspace Configuration v1.0")
    print("Width:", WORKSPACE_WIDTH_CM, "cm")
    print("Depth:", WORKSPACE_DEPTH_CM, "cm")
    print("Marker count:", len(MARKER_MAP_CM))
    print("Map validation:", validate_marker_map())

    for marker_id, coordinates in MARKER_MAP_CM.items():
        print(f"ID {marker_id}: {coordinates}")
