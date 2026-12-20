
import cv2
import time

CAMERA_INDEX = 0
TOTAL_FRAMES = 10
FRAME_INTERVAL = 0.5

def main():
    print("Opening camera...")

    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_V4L2)

    if not cap.isOpened():
        print("ERROR: Could not open camera.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"Camera resolution: {actual_width}x{actual_height}")

    dictionary = cv2.aruco.getPredefinedDictionary(
        cv2.aruco.DICT_4X4_50
    )

    parameters = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(dictionary, parameters)

    try:
        print("\nStarting 10-frame detection test...\n")

        for i in range(TOTAL_FRAMES):
            ret, frame = cap.read()

            if not ret:
                print(f"Frame {i + 1}: Camera read failed")
                continue

            corners, ids, rejected = detector.detectMarkers(frame)

            if ids is not None:
                detected_ids = sorted(ids.flatten().tolist())
            else:
                detected_ids = []

            print(
                f"Frame {i + 1}: "
                f"Detected={detected_ids}, "
                f"Rejected candidates={len(rejected)}"
            )

            # Display detected markers
            display = frame.copy()

            if ids is not None:
                cv2.aruco.drawDetectedMarkers(display, corners, ids)

            cv2.imshow("ArUco Detection Test", display)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break

            time.sleep(FRAME_INTERVAL)

    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("\nCamera released.")

if __name__ == "__main__":
    main()
