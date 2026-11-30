import cv2

#opening camera (0 for the default camera)
videoCap = cv2.VideoCapture(0)

#reading image
success, img = videoCap.read()

#showing image on separate window (only if read was successfull)
if success:
    cv2.imshow("CamOutput", img)
    cv2.waitKey(1)