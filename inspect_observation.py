import cv2

from perception.workspace_perception import (
    initialize_aruco_detector,
    detect_markers
)

camera = cv2.VideoCapture(0, cv2.CAP_V4L2)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

detector = initialize_aruco_detector()

try:
    while True:
        ret, frame = camera.read()

        if not ret:
            print("Camera frame unavailable.")
            break

        markers = detect_markers(frame, detector)

        for marker_id, data in markers.items():
            corners = data["corners_px"]

            for i in range(4):
                p1 = tuple(map(int, corners[i]))
                p2 = tuple(map(int, corners[(i + 1) % 4]))

                cv2.line(frame, p1, p2, (0, 255, 0), 2)

            cv2.putText(
                frame,
                f"ID: {marker_id}",
                tuple(map(int, data["center_px"])),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        print("Detected marker IDs:", list(markers.keys()))

        cv2.imshow("Marker Inspection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
