"""
AirClick Camera - Enhanced Edition
====================================
Gesture-controlled selfie app with multi-gesture support, GUI overlays,
advanced filters, cross-platform audio, and video recording.

Gestures:
  ✌️  Peace Sign     → Take a selfie (after countdown)
  👍  Thumbs Up      → Start/Stop video recording
  ✊  Fist           → Cycle through filters
  🖐  Open Palm      → Show/Hide the HUD overlay
  🤙  Pinky+Thumb    → Quit the app

Author: Enhanced from AirClick-Camer by tubakhxn
"""

import cv2
import mediapipe as mp
import numpy as np
import os
import time
import threading
import platform
from datetime import datetime
from filters import apply_filter, FILTER_NAMES
from utils import draw_hud, draw_countdown, play_beep, draw_gesture_label

# ─── CONFIG ──────────────────────────────────────────────────────────────────
OUTPUT_DIR        = "captures"
DELAY_SECONDS     = 3          # countdown before selfie
FRAME_SKIP        = 2          # process every Nth frame for hand detection
RESOLUTION        = (1280, 720) # webcam resolution (w, h)
MODEL_COMPLEXITY  = 0          # 0 = fast, 1 = balanced, 2 = accurate
GESTURE_HOLD_FRAMES = 8        # frames a gesture must be held to trigger
# ─────────────────────────────────────────────────────────────────────────────

os.makedirs(OUTPUT_DIR, exist_ok=True)

mp_hands   = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_styles  = mp.solutions.drawing_styles


# ─── GESTURE DETECTION ───────────────────────────────────────────────────────

def fingers_up(lm, handedness):
    """Return list of [thumb, index, middle, ring, pinky] booleans."""
    tips   = [4, 8, 12, 16, 20]
    joints = [3, 6, 10, 14, 18]
    up = []
    # Thumb: compare x instead of y (horizontal)
    if handedness == "Right":
        up.append(lm[tips[0]].x < lm[joints[0]].x)
    else:
        up.append(lm[tips[0]].x > lm[joints[0]].x)
    # Other fingers: tip y < pip y means finger is up
    for i in range(1, 5):
        up.append(lm[tips[i]].y < lm[joints[i]].y)
    return up


def classify_gesture(lm, handedness):
    up = fingers_up(lm, handedness)
    thumb, index, middle, ring, pinky = up

    if not thumb and index and middle and not ring and not pinky:
        return "peace"
    if thumb and not index and not middle and not ring and not pinky:
        return "thumbs_up"
    if not thumb and not index and not middle and not ring and not pinky:
        return "fist"
    if thumb and index and middle and ring and pinky:
        return "open_palm"
    if thumb and not index and not middle and not ring and pinky:
        return "shaka"
    return "none"


# ─── APP STATE ────────────────────────────────────────────────────────────────

class AppState:
    def __init__(self):
        self.filter_index     = 0
        self.show_hud         = True
        self.is_recording     = False
        self.video_writer     = None
        self.countdown_active = False
        self.countdown_start  = 0
        self.last_gesture     = "none"
        self.gesture_hold     = 0
        self.cooldown_until   = 0   # timestamp to ignore gestures until
        self.status_msg       = "Ready  ✌️ Peace → Selfie"
        self.last_capture     = None  # path of last saved image


def set_cooldown(state, seconds=2.0):
    state.cooldown_until = time.time() + seconds


# ─── CAPTURE / RECORDING ─────────────────────────────────────────────────────

def save_selfie(frame, filter_index, state):
    ts          = datetime.now().strftime("%Y%m%d_%H%M%S")
    orig_path   = os.path.join(OUTPUT_DIR, f"selfie_{ts}.jpg")
    filt_path   = os.path.join(OUTPUT_DIR, f"filtered_selfie_{ts}.jpg")

    cv2.imwrite(orig_path, frame)
    filtered = apply_filter(frame, filter_index)
    cv2.imwrite(filt_path, filtered)

    state.last_capture = filt_path
    state.status_msg   = f"📸 Saved! {os.path.basename(filt_path)}"
    play_beep()
    print(f"[INFO] Selfie saved: {orig_path}  |  {filt_path}")


def start_recording(state, frame_size):
    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    path     = os.path.join(OUTPUT_DIR, f"video_{ts}.avi")
    fourcc   = cv2.VideoWriter_fourcc(*"XVID")
    state.video_writer = cv2.VideoWriter(path, fourcc, 20.0, frame_size)
    state.is_recording = True
    state.status_msg   = "🔴 Recording…  👍 again to stop"
    print(f"[INFO] Recording started: {path}")


def stop_recording(state):
    if state.video_writer:
        state.video_writer.release()
        state.video_writer = None
    state.is_recording = False
    state.status_msg   = "⏹ Recording saved."
    print("[INFO] Recording stopped.")


# ─── MAIN LOOP ───────────────────────────────────────────────────────────────

def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  RESOLUTION[0])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, RESOLUTION[1])

    state       = AppState()
    frame_count = 0
    cached_lms  = None
    cached_hand = "Right"

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=MODEL_COMPLEXITY,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    ) as hands:

        print("[INFO] AirClick Camera started. Press Q to quit.")

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame       = cv2.flip(frame, 1)
            frame_count += 1
            h, w        = frame.shape[:2]
            now         = time.time()

            # ── Hand detection (every FRAME_SKIP frames) ──
            if frame_count % FRAME_SKIP == 0:
                rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(rgb)
                if results.multi_hand_landmarks:
                    cached_lms  = results.multi_hand_landmarks[0].landmark
                    cached_hand = results.multi_handedness[0].classification[0].label
                else:
                    cached_lms = None

            # ── Draw hand skeleton ──
            if cached_lms and frame_count % FRAME_SKIP == 0 and results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(
                    frame,
                    results.multi_hand_landmarks[0],
                    mp_hands.HAND_CONNECTIONS,
                    mp_styles.get_default_hand_landmarks_style(),
                    mp_styles.get_default_hand_connections_style(),
                )

            # ── Gesture classification ──
            current_gesture = "none"
            if cached_lms:
                current_gesture = classify_gesture(cached_lms, cached_hand)

            # Gesture hold counter
            if current_gesture == state.last_gesture and current_gesture != "none":
                state.gesture_hold += 1
            else:
                state.gesture_hold = 0
            state.last_gesture = current_gesture

            triggered = (
                state.gesture_hold == GESTURE_HOLD_FRAMES
                and now > state.cooldown_until
                and not state.countdown_active
            )

            # ── Handle gestures ──
            if triggered:
                if current_gesture == "peace":
                    state.countdown_active = True
                    state.countdown_start  = now
                    state.status_msg       = "📸 Get ready…"
                    set_cooldown(state, DELAY_SECONDS + 1.5)

                elif current_gesture == "thumbs_up":
                    if not state.is_recording:
                        start_recording(state, (w, h))
                    else:
                        stop_recording(state)
                    set_cooldown(state, 2.0)

                elif current_gesture == "fist":
                    state.filter_index = (state.filter_index + 1) % len(FILTER_NAMES)
                    state.status_msg   = f"🎨 Filter: {FILTER_NAMES[state.filter_index]}"
                    set_cooldown(state, 1.5)

                elif current_gesture == "open_palm":
                    state.show_hud   = not state.show_hud
                    state.status_msg = f"HUD {'ON' if state.show_hud else 'OFF'}"
                    set_cooldown(state, 1.5)

                elif current_gesture == "shaka":
                    print("[INFO] Shaka → Quit.")
                    break

            # ── Countdown & capture ──
            if state.countdown_active:
                elapsed   = now - state.countdown_start
                remaining = DELAY_SECONDS - elapsed
                if remaining > 0:
                    draw_countdown(frame, int(remaining) + 1)
                else:
                    state.countdown_active = False
                    clean = frame.copy()
                    threading.Thread(
                        target=save_selfie,
                        args=(clean, state.filter_index, state),
                        daemon=True,
                    ).start()

            # ── Apply filter to display ──
            display = apply_filter(frame, state.filter_index)

            # ── Video recording ──
            if state.is_recording and state.video_writer:
                state.video_writer.write(display)
                # Blinking red dot
                if int(now * 2) % 2 == 0:
                    cv2.circle(display, (w - 30, 30), 12, (0, 0, 255), -1)

            # ── HUD overlay ──
            if state.show_hud:
                draw_hud(display, state, FILTER_NAMES)

            # ── Gesture label ──
            if current_gesture != "none":
                draw_gesture_label(display, current_gesture)

            cv2.imshow("AirClick Camera ✌️", display)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:
                break
            elif key == ord("f"):
                state.filter_index = (state.filter_index + 1) % len(FILTER_NAMES)
                state.status_msg   = f"🎨 Filter: {FILTER_NAMES[state.filter_index]}"
            elif key == ord("h"):
                state.show_hud = not state.show_hud

    # ── Cleanup ──
    if state.is_recording:
        stop_recording(state)
    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] App closed.")


if __name__ == "__main__":
    main()
