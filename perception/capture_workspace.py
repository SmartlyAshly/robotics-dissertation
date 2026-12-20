
import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Could not open camera.")
    exit()

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print("Camera ready.")
print("Press SPACE to capture an image.")
print("Press Q to quit.")

while True:
    ret, frame = camera.read()

    if not ret:
        print("Failed to capture frame.")
        break

    cv2.imshow("Workspace Capture", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord(' '):
        cv2.imwrite("workspace_objects2.jpg", frame)
        print("Image saved as workspace_objects.jpg")
        break

    elif key == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()
