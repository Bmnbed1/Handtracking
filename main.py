import cv2
import mediapipe as mp
import numpy as np
from pynput import keyboard, mouse
import time
import zhmiscellany.misc as zmi
from global_hotkeys import *

# Config
SMOOTHING = 5  # Higher = smoother movement but more lag.
plocX, plocY = 0, 0  # Previous finger position
clocX, clocY = 0, 0  # Current finger position

isnt_alive = False
can_click = True

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
pTime = 0
keycontroller = keyboard.Controller()
mousecontroller = mouse.Controller()

def nothing(x):
    pass

def calculate_distance(landmark1, landmark2):
    # Extract coordinates
    x1, y1, z1 = landmark1.x, landmark1.y, landmark1.z
    x2, y2, z2 = landmark2.x, landmark2.y, landmark2.z

    # Calculate Euclidean distance in 3D space
    distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2 + (z2 - z1)**2)
    return distance

def drawline(dip, tip, color, width, length):
    Pxy = (int(dip.x * w), int(dip.y * h))  
    Txy = (int(tip.x * w), int(tip.y * h))

    Dxy = ((Txy[0] + length * (Txy[0] - Pxy[0])),(Txy[1] + length * (Txy[1] - Pxy[1])))

    cv2.line(frame,(Pxy[0], Pxy[1]),(Dxy[0], Dxy[1]),color,width)

# Exiting Global Hotkeys
def exit_application():
    global isnt_alive
    stop_checking_hotkeys()
    isnt_alive = True

bindings = [
    ["control + Q", None, exit_application, False],
]

register_hotkeys(bindings)

start_checking_hotkeys()

# Open a video capture object (0 for the default camera)
cap = cv2.VideoCapture(0)

# Display GUI
cv2.namedWindow('Hand Recognition')
cv2.createTrackbar('Length', 'Hand Recognition', 0, 5, nothing)
cv2.createTrackbar('Cursor', 'Hand Recognition', 0, 1, nothing)


with mp_hands.Hands(
    max_num_hands=2,
    model_complexity=0,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5) as hands:

    while cap.isOpened():
        ret, frame = cap.read()
        
        if not ret:
            continue

        frame = cv2.flip(frame,1)
        
        # Width and Height
        h, w, _ = frame.shape
        sw, sh = zmi.get_actual_screen_resolution()

        # Fps Calculation
        cTime = time.time()
        fps = 1 / (cTime - pTime)
        pTime = cTime

        # Display Fps
        #cv2.putText(frame, f"FPS: {int(fps)}", (10, 40), 
        #cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)

        # Convert the frame to RGB format
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame to detect hands
        results = hands.process(frame_rgb)
        
        # Check if hands are detected
        if results.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness,):
                # Draw landmarks on the frame
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS, mp_drawing_styles.get_default_hand_landmarks_style(), mp_drawing_styles.get_default_hand_connections_style())

                # Finger Controls
                hand_label = handedness.classification[0].label

                wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
                index_mcp = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_MCP]
                index_pip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_PIP]
                index_dip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_DIP]
                index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                thumb_ip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_IP]
                thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
                middle_dip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_DIP]
                middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
                ring_dip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_DIP]
                ring_tip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
                pinky_dip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_DIP]
                pinky_tip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]

                length = cv2.getTrackbarPos('Length', 'Hand Recognition')
                mousetoggle = cv2.getTrackbarPos('Cursor', 'Hand Recognition')

                # Drawing
                drawline(thumb_ip, thumb_tip, (180,229,255), 2, length)
                drawline(index_dip, index_tip, (128,64,128), 2, length)
                drawline(middle_dip, middle_tip, (0,204,255), 2, length)
                drawline(ring_dip, ring_tip, (48,255,48), 2, length)
                drawline(pinky_dip, pinky_tip, (192,101,21), 2, length)
        
                # Mouse Movement
                x = int(index_mcp.x * w)
                y = int(index_mcp.y * h)
                mouse_x = np.interp(x, (0, w), (0, sw))
                mouse_y = np.interp(y, (0, h), (0, sh))

                clocX = plocX + (mouse_x - plocX) / SMOOTHING
                clocY = plocY + (mouse_y - plocY) / SMOOTHING

                if mousetoggle == 1  and hand_label == "Right":
                    mousecontroller.position = (clocX,clocY)
                    if calculate_distance(thumb_tip, index_tip) <= 0.1:
                        mousecontroller.press(mouse.Button.left)
                        can_click = False
                    elif can_click == False:
                        mousecontroller.release(mouse.Button.left)
                        can_click = True

                plocX, plocY = clocX, clocY
                
                # Finger Buttons
                def control_key(x, y, hand, input):
                    if calculate_distance(x, y) <= 0.1 and hand_label == hand:
                        keycontroller.press(input)
                        print(hand_label, input)
                    else:
                        keycontroller.release(input)

                #control_key(thumb_tip, index_tip, "Left", keyboard.Key.space)
                #control_key(thumb_tip, index_tip, "Right", "w")
                #control_key(thumb_tip, middle_tip, "Right", "a")
                #control_key(thumb_tip, ring_tip, "Right", "s")
                #control_key(thumb_tip, pinky_tip, "Right", "d")
                #control_key(thumb_tip, index_tip, "Left", "1")
                #control_key(thumb_tip, middle_tip, "Left", "2")
                #control_key(thumb_tip, ring_tip, "Left", "3")
                #control_key(thumb_tip, pinky_tip, "Left", "4")

        # Display the frame with hand landmarks
        cv2.imshow('Hand Recognition', frame)
        
        # Exit when 'q' is pressed
        if cv2.waitKey(1) & isnt_alive:
            break

# Release the video capture object and close the OpenCV windows
cap.release()
cv2.destroyAllWindows()