import cv2, mediapipe as mp, numpy as np
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc
Hands = mp.solutions.hands
hands = Hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
draw = mp.solutions.drawing_utils
TH, IX = Hands.HandLandmark.THUMB_TIP, Hands.HandLandmark.INDEX_FINGER_TIP
try:
    dev = AudioUtilities.GetDefaultOutputDevice() if hasattr(AudioUtilities, "GetDefaultOutputDevice") else AudioUtilities.GetSpeakers()
    volctl = dev.EndpointVolume.QueryInterface(IAudioEndpointVolume)
    minv, maxv = volctl.GetVolumeRange()[:2]
except Exception as e:
    print(f"Pycaw error: {e}"); exit()
cap = cv2.VideoCapture(0)
if not cap.isOpened(): print("Error: Webcam not accessible."); exit()
WIN = "Hand Gesture Control"; cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
FAR = 150  # (given) widest finger distance in pixels (class used 300, too wide for most webcams)
while True:
    ok, img = cap.read()
    if not ok: break
    img = cv2.flip(img, 1); h, w = img.shape[:2]
    # TODO 3a: Show the help text at (10, 30), size 0.6, white (255,255,255), thickness 2:
    #          "Right hand: Volume   Left hand: Brightness   q: quit"
    res = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if res.multi_hand_landmarks and res.multi_handedness:
        for i, hand in enumerate(res.multi_hand_landmarks):
            label = res.multi_handedness[i].classification[0].label
            draw.draw_landmarks(img, hand, Hands.HAND_CONNECTIONS)
            lm = hand.landmark
            tp = (int(lm[TH].x*w), int(lm[TH].y*h)); ip = (int(lm[IX].x*w), int(lm[IX].y*h))
            cv2.circle(img, tp, 10, (255,0,0), cv2.FILLED); cv2.circle(img, ip, 10, (255,0,0), cv2.FILLED)
            cv2.line(img, tp, ip, (0,255,0), 3)
            dist = 0  # TODO 1a: replace 0 with the distance between thumb tip (tp) and index tip (ip), using np.hypot
            if label == "Left":  # real RIGHT hand -> volume (frame is flipped)
                v = minv  # TODO 1b: replace minv with np.interp: map dist from [30, FAR] to [minv, maxv]
                try: pass  # TODO 1c: replace pass with the call that sets the master volume to v (volctl)
                except Exception as e: print(f"Volume error: {e}")
                bar, pct = 400, 0  # TODO 1d: replace with np.interp lines: bar maps [30, FAR] to [400, 150], pct maps it to [0, 100]. Wrap both in int()
                cv2.rectangle(img, (50,150), (85,400), (255,0,0), 2); cv2.rectangle(img, (50,bar), (85,400), (255,0,0), cv2.FILLED)
                cv2.putText(img, f"{pct}%", (40,450), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 3)
                # TODO 3b: Show "Distance: " and int(dist) at (40, 125), size 0.7, blue (255,0,0), thickness 2.
                # TODO 4: Use if / elif / else to make a word called level: pct below 33 = "Low", below 66 = "Medium", else "High".
                #         Show level at (40, 85), size 1, blue (255,0,0), thickness 3.
            elif label == "Right":  # real LEFT hand -> brightness
                b = 0  # TODO 2a: replace 0 with np.interp: map dist from [30, FAR] to [0, 100]. Wrap it in int()
                try: pass  # TODO 2b: replace pass with the call that sets the screen brightness to b (sbc)
                except Exception as e: print(f"Brightness error: {e}")
                bar = 400; x1, x2 = w-85, w-50  # TODO 2c: replace 400 with int(np.interp(...)) like the volume bar
                cv2.rectangle(img, (x1,150), (x2,400), (0,255,0), 2); cv2.rectangle(img, (x1,bar), (x2,400), (0,255,0), cv2.FILLED)
                cv2.putText(img, f"{b}%", (w-110,450), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 3)
                # TODO 3c: Show "Distance: " and int(dist) at (w-170, 125), size 0.7, green (0,255,0), thickness 2.
    cv2.imshow(WIN, img)
    k = cv2.waitKey(1) & 0xFF
    if k in (27, ord("q")): break
    try:
        if cv2.getWindowProperty(WIN, cv2.WND_PROP_VISIBLE) < 1: break
    except cv2.error:
        break
cap.release(); cv2.destroyAllWindows()