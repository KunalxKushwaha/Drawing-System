# import os
# import cv2
# import mediapipe as mp
# import numpy as np

# os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# mp_drawing = mp.solutions.drawing_utils
# mp_hands = mp.solutions.hands

# capture = cv2.VideoCapture(0)

# if not capture.isOpened():
#     print("Error: Could not open webcam.")
#     exit()

# canvas = None

# draw_color = (255, 0, 0)
# brush_thickness = 8
# eraser_radius = 60

# prev_x, prev_y = 0, 0
# mode_text = "IDLE"
# eraser_status = "OFF"

# def fingers_up(hand_landmarks):
#     tips = [8, 12, 16, 20]
#     fingers = []

#     if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
#         fingers.append(1)
#     else:
#         fingers.append(0)

#     for tip in tips:
#         if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
#             fingers.append(1)
#         else:
#             fingers.append(0)

#     return fingers

# with mp_hands.Hands(
#     static_image_mode=False,
#     max_num_hands=1,
#     min_detection_confidence=0.8,
#     min_tracking_confidence=0.5
# ) as hands:

#     while True:
#         ret, frame = capture.read()
#         if not ret:
#             continue

#         frame = cv2.flip(frame, 1)

#         if canvas is None:
#             canvas = np.zeros_like(frame)

#         image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         result = hands.process(image_rgb)

#         mode_text = "IDLE"
#         eraser_status = "OFF"

#         if result.multi_hand_landmarks:
#             for hand_landmarks in result.multi_hand_landmarks:

#                 mp_drawing.draw_landmarks(
#                     frame,
#                     hand_landmarks,
#                     mp_hands.HAND_CONNECTIONS
#                 )

#                 h, w, c = frame.shape
#                 index_tip = hand_landmarks.landmark[8]
#                 cx, cy = int(index_tip.x * w), int(index_tip.y * h)

#                 fingers = fingers_up(hand_landmarks)

#                 # COLOR SELECTION
#                 if fingers == [0,1,1,0,0]:
#                     draw_color = (0, 255, 0)

#                 elif fingers == [0,1,0,1,0]:
#                     draw_color = (0, 0, 255)

#                 elif fingers == [0,1,0,0,1]:
#                     draw_color = (0, 255, 255)

#                 elif fingers == [0,1,0,0,0]:
#                     draw_color = (255, 0, 0)

#                 # ERASER MODE
#                 if fingers == [1,1,1,1,1]:
#                     palm = hand_landmarks.landmark[9]
#                     px, py = int(palm.x * w), int(palm.y * h)
#                     cv2.circle(canvas, (px, py), eraser_radius, (0,0,0), -1)
#                     mode_text = "ERASING"
#                     eraser_status = "ON"
#                     prev_x, prev_y = 0, 0

#                 # DRAW MODE
#                 elif fingers[1] == 1 and fingers[2] == 0:
#                     mode_text = "DRAWING"

#                     if prev_x == 0 and prev_y == 0:
#                         prev_x, prev_y = cx, cy

#                     cv2.line(canvas, (prev_x, prev_y), (cx, cy), draw_color, brush_thickness)
#                     prev_x, prev_y = cx, cy

#                 else:
#                     prev_x, prev_y = 0, 0

#         # Merge canvas
#         gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
#         _, inv = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY_INV)
#         inv = cv2.cvtColor(inv, cv2.COLOR_GRAY2BGR)
#         frame = cv2.bitwise_and(frame, inv)
#         frame = cv2.bitwise_or(frame, canvas)

#         # ==========================
#         # NAVIGATION BAR UI
#         # ==========================

#         cv2.rectangle(frame, (0, 0), (frame.shape[1], 70), (40, 40, 40), -1)

#         # Color Indicator
#         cv2.putText(frame, "COLOR:", (20, 45),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
#         cv2.circle(frame, (120, 35), 15, draw_color, -1)

#         # Mode Indicator
#         cv2.putText(frame, f"MODE: {mode_text}", (200, 45),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

#         # Eraser Indicator
#         cv2.putText(frame, f"ERASER: {eraser_status}", (450, 45),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

#         cv2.imshow("AI Air Drawing System", frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

# capture.release()
# cv2.destroyAllWindows()