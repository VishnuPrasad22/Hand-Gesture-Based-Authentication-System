import streamlit as st
import cv2
import mediapipe as mp
import json

st.title("Hand Gesture Password System")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

password_file = "gesture_password.json"

if "mode" not in st.session_state:
    st.session_state.mode = "register"

if "sequence" not in st.session_state:
    st.session_state.sequence = []

if "gesture_buffer" not in st.session_state:
    st.session_state.gesture_buffer = []

buffer_size = 7


def detect_gesture(lm):

    fingers = []

    # thumb
    if abs(lm[4].x - lm[5].x) > 0.05:
        fingers.append(1)
    else:
        fingers.append(0)

    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]

    for tip, pip in zip(tips, pips):
        if lm[tip].y < lm[pip].y:
            fingers.append(1)
        else:
            fingers.append(0)

    count = sum(fingers)

    return str(count)


frame_placeholder = st.empty()

col1, col2, col3 = st.columns(3)

save_btn = col1.button("Save Password")
login_btn = col2.button("Login")
backspace_btn = col3.button("Backspace")


while cap.isOpened():

    success, img = cap.read()

    if not success:
        st.error("Camera not detected")
        break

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

            lm_list = []

            for lm in hand_landmarks.landmark:
                lm_list.append(lm)

            gesture = detect_gesture(lm_list)

    else:
        st.session_state.gesture_buffer = []

    if gesture is not None:

        st.session_state.gesture_buffer.append(gesture)

        if len(st.session_state.gesture_buffer) > buffer_size:
            st.session_state.gesture_buffer.pop(0)

        if len(st.session_state.gesture_buffer) == buffer_size:

            if len(st.session_state.sequence) == 0 or st.session_state.sequence[-1] != gesture:
                st.session_state.sequence.append(gesture)

            st.session_state.gesture_buffer = []

    cv2.putText(img, f"Gesture: {gesture}", (10,50),
                cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)

    cv2.putText(img, f"Mode: {st.session_state.mode}", (10,100),
                cv2.FONT_HERSHEY_SIMPLEX,1,(255,0,0),2)

    cv2.putText(img, f"Sequence: {' '.join(st.session_state.sequence)}", (10,150),
                cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,0),2)

    frame_placeholder.image(img, channels="BGR")


    # SAVE PASSWORD
    if save_btn and st.session_state.mode == "register":

        with open(password_file, "w") as f:
            json.dump(st.session_state.sequence, f)

        st.success("Password Saved")

        st.session_state.sequence = []
        st.session_state.mode = "login"


    # LOGIN
    if login_btn and st.session_state.mode == "login":

        with open(password_file) as f:
            password = json.load(f)

        if st.session_state.sequence == password:

            st.success("ACCESS GRANTED")

            cap.release()
            break

        else:
            st.error("ACCESS DENIED")
            st.session_state.sequence = []


    # BUTTON BACKSPACE
    if backspace_btn:
        if st.session_state.sequence:
            st.session_state.sequence.pop()


    # KEYBOARD BACKSPACE (press 'b')
    key = cv2.waitKey(1) & 0xFF

    if key == ord('b'):
        if st.session_state.sequence:
            st.session_state.sequence.pop()

    if key == ord('q'):
        cap.release()
        break