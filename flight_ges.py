import cv2
from cvzone.HandTrackingModule import HandDetector
from cvzone.FaceMeshModule import FaceMeshDetector
import pydirectinput
import time

# 1. Setup Camera
cap = cv2.VideoCapture(0)
cap.set(3, 320)
cap.set(4, 240)

# 2. Initialize Detectors
handDetector = HandDetector(detectionCon=0.6, maxHands=2)
faceDetector = FaceMeshDetector(maxFaces=1)

# Status Tracking Variables
pTime = 0
is_space_pressed = False
is_shift_pressed = False
last_move = "NEUTRAL"
last_steer = "STRAIGHT"

print("\n" + "="*30)
print("   FLIGHT SYSTEM ONLINE")
print("="*30)
print("LEFT Hand (Open)  -> SPACE (Fire)")
print("RIGHT Hand (Open) -> SHIFT (Boost)")
print("Head UP/DOWN      -> W / S")
print("Head LEFT/RIGHT   -> A / D")
print("="*30 + "\n")

while True:
    success, img = cap.read()
    if not success: break
    img = cv2.flip(img, 1)

    # Calculate FPS
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    # --- 1. HAND TRACKING (TERMINAL LOGGING) ---
    hands, img = handDetector.findHands(img, draw=True)
    
    left_hand_open = False
    right_hand_open = False

    if hands:
        for hand in hands:
            fingers = handDetector.fingersUp(hand)
            is_open = fingers == [1, 1, 1, 1, 1]
            
            if hand["type"] == "Left":
                if is_open: left_hand_open = True
            if hand["type"] == "Right":
                if is_open: right_hand_open = True

    # Left Hand -> Space (Fire)
    if left_hand_open and not is_space_pressed:
        pydirectinput.keyDown('space')
        is_space_pressed = True
        print("[TERMINAL] LEFT HAND: OPEN  -> [SPACE HELD]")
    elif not left_hand_open and is_space_pressed:
        pydirectinput.keyUp('space')
        is_space_pressed = False
        print("[TERMINAL] LEFT HAND: CLOSED -> [SPACE RELEASED]")

    # Right Hand -> Shift (Boost)
    if right_hand_open and not is_shift_pressed:
        pydirectinput.keyDown('shift')
        is_shift_pressed = True
        print("[TERMINAL] RIGHT HAND: OPEN -> [SHIFT HELD]")
    elif not right_hand_open and is_shift_pressed:
        pydirectinput.keyUp('shift')
        is_shift_pressed = False
        print("[TERMINAL] RIGHT HAND: CLOSED -> [SHIFT RELEASED]")

    # --- 2. FACE TRACKING (TERMINAL LOGGING) ---
    img, faces = faceDetector.findFaceMesh(img, draw=True)
    if faces:
        nose = faces[0][1]
        
        # Forward/Backward
        current_move = "NEUTRAL"
        if nose[1] < 100:
            current_move = "FORWARD (W)"
            pydirectinput.keyDown('w'); pydirectinput.keyUp('s')
        elif nose[1] > 140:
            current_move = "BACKWARD (S)"
            pydirectinput.keyDown('s'); pydirectinput.keyUp('w')
        else:
            pydirectinput.keyUp('w'); pydirectinput.keyUp('s')

        if current_move != last_move:
            print(f"[TERMINAL] MOVE: {current_move}")
            last_move = current_move

        # Steering
        current_steer = "STRAIGHT"
        if nose[0] < 130:
            current_steer = "STEER LEFT (A)"
            pydirectinput.keyDown('a'); pydirectinput.keyUp('d')
        elif nose[0] > 190:
            current_steer = "STEER RIGHT (D)"
            pydirectinput.keyDown('d'); pydirectinput.keyUp('a')
        else:
            pydirectinput.keyUp('a'); pydirectinput.keyUp('d')

        if current_steer != last_steer:
            print(f"[TERMINAL] STEER: {current_steer}")
            last_steer = current_steer

    # --- 3. UI OVERLAY ---
    cv2.putText(img, f'FPS: {int(fps)}', (10, 30), cv2.FONT_HERSHEY_PLAIN, 1.5, (0, 255, 0), 2)
    cv2.imshow("Sky Combat Pro Controller", img)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()