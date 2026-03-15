import cv2
import mediapipe as mp
import numpy as np

# --- SETTINGS ---
W, H = 1280, 720
BRUSH_SIZE = 15
ERASER_SIZE = 80

# --- MEDIAPIPE SETUP ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(model_complexity=1, min_detection_confidence=0.8, min_tracking_confidence=0.8)

cap = cv2.VideoCapture(0)
cap.set(3, W)
cap.set(4, H)

# Canvas to store drawing
canvas = np.zeros((H, W, 3), np.uint8)

# State Variables
xp, yp = 0, 0
draw_color = (255, 0, 255) # Starting color: Purple



while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    # Define UI Palette Boxes
    cv2.rectangle(img, (10, 10), (210, 100), (255, 0, 0), -1)    # Blue
    cv2.rectangle(img, (230, 10), (430, 100), (0, 255, 0), -1)   # Green
    cv2.rectangle(img, (450, 10), (650, 100), (0, 0, 255), -1)   # Red
    cv2.putText(img, "PALM = ERASER", (800, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            # Extract landmark coordinates
            lms = []
            for id, lm in enumerate(hand_lms.landmark):
                lms.append([int(lm.x * W), int(lm.y * H)])

            # Finger Tips
            idx_x, idx_y = lms[8]   # Index
            mid_x, mid_y = lms[12]  # Middle
            pnk_x, pnk_y = lms[20]  # Pinky
            thmb_x, thmb_y = lms[4] # Thumb

            # CHECK GESTURES
            # 1. ERASER MODE (All fingers spread - Palm open)
            # Logic: Distance between Thumb and Pinky is large
            dist_palm = np.hypot(thmb_x - pnk_x, thmb_y - pnk_y)
            
            # 2. SELECTION MODE (Index and Middle both up)
            # Logic: Both tips are significantly higher than their knuckles
            selection_mode = idx_y < lms[6][1] and mid_y < lms[10][1]

            # 3. DRAWING MODE (Only Index up)
            drawing_mode = idx_y < lms[6][1] and mid_y > lms[10][1]

            # --- EXECUTION LOGIC ---
            
            # A. Priority 1: Eraser (Open Palm)
            if dist_palm > 180: 
                cv2.circle(img, (idx_x, idx_y), ERASER_SIZE, (0,0,0), -1)
                cv2.circle(canvas, (idx_x, idx_y), ERASER_SIZE, (0,0,0), -1)
                xp, yp = 0, 0 # Reset line
                mode = "ERASING"

            # B. Priority 2: Selection (Changing Color)
            elif selection_mode:
                xp, yp = 0, 0 
                if idx_y < 100:
                    if 10 < idx_x < 210: draw_color = (255, 0, 0)
                    elif 230 < idx_x < 430: draw_color = (0, 255, 0)
                    elif 450 < idx_x < 650: draw_color = (0, 0, 255)
                cv2.rectangle(img, (idx_x-10, idx_y-10), (mid_x+10, mid_y+10), draw_color, -1)
                mode = "SELECTING"

            # C. Priority 3: Drawing (Single Finger)
            elif drawing_mode:
                cv2.circle(img, (idx_x, idx_y), 10, draw_color, -1)
                if xp == 0 and yp == 0:
                    xp, yp = idx_x, idx_y
                
                cv2.line(canvas, (xp, yp), (idx_x, idx_y), draw_color, BRUSH_SIZE)
                xp, yp = idx_x, idx_y
                mode = "DRAWING"
            
            else:
                xp, yp = 0, 0 # Reset if hand is idle

    # --- MERGE CANVAS ---
    img_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, img_inv = cv2.threshold(img_gray, 20, 255, cv2.THRESH_BINARY_INV)
    img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
    img = cv2.bitwise_and(img, img_inv)
    img = cv2.bitwise_or(img, canvas)

    cv2.imshow("Air Canvas Ultimate", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break