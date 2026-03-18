import cv2
import mediapipe as mp
import json

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

password_file = "gesture_password.json"

mode = "register"
input_sequence = []

gesture_buffer = []
buffer_size = 7


def detect_gesture(lm):

    fingers = []

    # -- THUMB --
    if abs(lm[4].x - lm[5].x) > 0.05:
        fingers.append(1)
    else:
        fingers.append(0)

    # ----- OTHER FINGERS -----
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]

    for tip, pip in zip(tips, pips):

        if lm[tip].y < lm[pip].y:
            fingers.append(1)
        else:
            fingers.append(0)

    count = sum(fingers)

    if count == 0:
        return None

    return str(count)


while True:

    success, img = cap.read()
    img = cv2.flip(img, 1)

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    gesture = None

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                img,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            lm_list = []  # contains land marks

            for lm in hand_landmarks.landmark:
                lm_list.append(lm)

            gesture = detect_gesture(lm_list)

    else:
        gesture_buffer = []

    cv2.putText(img, f"Gesture: {gesture}", (10,50),
                cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)

    cv2.putText(img, f"Mode: {mode}", (10,100),
                cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),2)

    cv2.putText(img, f"Sequence: {input_sequence}", (10,150),
                cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,0),2)

    cv2.putText(img,"S=Save  L=Login  B=Backspace  Q=Quit",
                (10,420),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255,255,255),
                2)

    # stabilize gesture
    if gesture is not None:

        gesture_buffer.append(gesture)

        if len(gesture_buffer) > buffer_size:
            gesture_buffer.pop(0)

        if gesture_buffer.count(gesture) == buffer_size:

            if len(input_sequence) == 0 or input_sequence[-1] != gesture:
                input_sequence.append(gesture)
                print("Gesture added:", gesture)

            gesture_buffer = []

    cv2.imshow("Gesture Password System", img)

    key = cv2.waitKey(1)

    # SAVE PASSWORD
    if key == ord('s') and mode == "register":

        with open(password_file, "w") as f:
            json.dump(input_sequence, f)

        print("Password saved:", input_sequence)

        input_sequence = []
        mode = "login"

    # BACKSPACE 
    if key == ord('b'):

        if len(input_sequence) > 0:
            removed = input_sequence.pop()
            print("Removed gesture:", removed)

    # LOGIN CHECK
    if key == ord('l') and mode == "login":

        with open(password_file) as f:
            password = json.load(f)

        print("Entered:", input_sequence)
        print("Saved:", password)

        if input_sequence == password:

            print("ACCESS GRANTED")

            cv2.putText(img,"ACCESS GRANTED",(10,450),
                        cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)

            cv2.imshow("Gesture Password System", img)
            cv2.waitKey(2000)

            cap.release()
            cv2.destroyAllWindows()
            break

        else:
            print("ACCESS DENIED")
            input_sequence = []

    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()