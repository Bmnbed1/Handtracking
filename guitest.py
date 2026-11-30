import cv2

image_path = r'guide.png' 
image = cv2.imread(image_path)

def nothing(x):
    pass

cv2.namedWindow('Trackbar Window')
cv2.createTrackbar('Threshold', 'Trackbar Window', 0, 255, nothing)
 
while True:
    threshold_value = cv2.getTrackbarPos('Threshold', 'Trackbar Window')
    _, thresh_img = cv2.threshold(image, threshold_value, 255, cv2.THRESH_BINARY)
    cv2.imshow('Trackbar Window', thresh_img)
 
    if cv2.waitKey(1) & 0xFF == 27:  # ESC key
        break
 
cv2.destroyAllWindows()