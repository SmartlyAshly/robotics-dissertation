
import cv2

image = cv2.imread("workspace_objects.jpg")

if image is None:
    print("Image could not be loaded.")
    exit()

hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

print("Click different regions of the image.")
print("Press Q to exit.\n")


def mouse_callback(event, x, y, flags, param):

    if event == cv2.EVENT_LBUTTONDOWN:

        bgr_value = image[y, x]
        hsv_value = hsv[y, x]

        print(
            f"Pixel ({x}, {y}) | "
            f"BGR: {bgr_value} | "
            f"HSV: {hsv_value}"
        )


cv2.namedWindow("HSV Pixel Sampler")
cv2.setMouseCallback("HSV Pixel Sampler", mouse_callback)

while True:

    cv2.imshow("HSV Pixel Sampler", image)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()
