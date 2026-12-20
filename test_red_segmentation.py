
import cv2
import numpy as np

cap = cv2.VideoCapture(0, cv2.CAP_V4L2)

if not cap.isOpened():
    raise RuntimeError("Could not open camera")

print("Press Q to exit.")

try:
    while True:
        ret, frame = cap.read()

        if not ret:
            break

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        lower1 = np.array([0, 80, 50])
        upper1 = np.array([10, 255, 255])

        lower2 = np.array([170, 80, 50])
        upper2 = np.array([179, 255, 255])

        mask1 = cv2.inRange(hsv, lower1, upper1)
        mask2 = cv2.inRange(hsv, lower2, upper2)

        red_mask = cv2.bitwise_or(mask1, mask2)

        contours, _ = cv2.findContours(
            red_mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        output = frame.copy()

        for contour in contours:
            area = cv2.contourArea(contour)

            if area > 50:
                x, y, w, h = cv2.boundingRect(contour)

                cv2.rectangle(
                    output, (x, y), (x+w, y+h),
                    (0, 255, 0), 2
                )

                cv2.putText(
                    output, f"{area:.0f}",
                    (x, y-5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (255, 255, 255), 1
                )

        cv2.imshow("Original with red candidates", output)
        cv2.imshow("Red segmentation mask", red_mask)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
