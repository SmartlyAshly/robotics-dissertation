
import cv2
import numpy as np

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Could not open camera.")
    exit()

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

points = []
frame = None

def mouse_callback(event, x, y, flags, param):
    global points

    if event == cv2.EVENT_LBUTTONDOWN and len(points) < 4:
        points.append([x, y])
        print(f"Point {len(points)} selected: ({x}, {y})")

while True:
    ret, frame = camera.read()
    if not ret:
        print("Camera capture failed.")
        break

    display = frame.copy()

    for i, point in enumerate(points):
        cv2.circle(display, tuple(point), 6, (0, 255, 255), -1)
        cv2.putText(
            display, str(i + 1),
            (point[0] + 8, point[1] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7,
            (0, 255, 255), 2
        )

    if len(points) == 4:
        polygon = np.array(points, dtype=np.int32)
        cv2.polylines(
            display, [polygon], True, (0, 255, 255), 2
        )

    cv2.imshow("Select Workspace Corners", display)
    cv2.setMouseCallback("Select Workspace Corners", mouse_callback)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('r'):
        points.clear()
        print("Selection reset.")

    elif key == 13:  # Enter
        if len(points) == 4:
            np.save("workspace_roi.npy", np.array(points))
            print("\nWorkspace ROI saved:")
            print(np.array(points))
            break
        else:
            print("Please select all four corners first.")

    elif key == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()
