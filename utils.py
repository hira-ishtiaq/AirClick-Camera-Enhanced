"""
utils.py — Drawing helpers & audio for AirClick Camera Enhanced
"""

import cv2
import numpy as np
import platform
import threading
import time

# ─── COLOUR PALETTE ──────────────────────────────────────────────────────────
C_WHITE   = (255, 255, 255)
C_BLACK   = (0,   0,   0)
C_GREEN   = (0,   220, 100)
C_CYAN    = (0,   220, 220)
C_YELLOW  = (0,   220, 220)
C_RED     = (60,  60,  220)
C_PURPLE  = (200, 80,  180)
C_ALPHA   = 0.55   # overlay transparency

GESTURE_EMOJI = {
    "peace":      "✌️  Peace  → Selfie",
    "thumbs_up":  "👍 Thumbs → Record",
    "fist":       "✊ Fist   → Filter",
    "open_palm":  "🖐 Palm   → HUD",
    "shaka":      "🤙 Shaka  → Quit",
    "none":       "",
}


# ─── HUD ─────────────────────────────────────────────────────────────────────

def draw_hud(frame, state, filter_names):
    h, w = frame.shape[:2]

    # Semi-transparent top bar
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 56), C_BLACK, -1)
    cv2.addWeighted(overlay, C_ALPHA, frame, 1 - C_ALPHA, 0, frame)

    # App title
    cv2.putText(frame, "AirClick Camera", (14, 36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, C_CYAN, 2, cv2.LINE_AA)

    # Current filter badge
    badge   = f"Filter: {filter_names[state.filter_index]}"
    (bw, _), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 1)
    cv2.putText(frame, badge, (w - bw - 14, 36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, C_GREEN, 2, cv2.LINE_AA)

    # Status message bar at bottom
    overlay2 = frame.copy()
    cv2.rectangle(overlay2, (0, h - 48), (w, h), C_BLACK, -1)
    cv2.addWeighted(overlay2, C_ALPHA, frame, 1 - C_ALPHA, 0, frame)
    cv2.putText(frame, state.status_msg, (14, h - 16),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, C_WHITE, 1, cv2.LINE_AA)

    # Gesture cheat-sheet (bottom-right)
    hints = [
        "✌️  → Selfie",
        "👍 → Record",
        "✊ → Filter",
        "🖐 → HUD",
        "🤙 → Quit",
    ]
    y0 = h - 48 - 28 * len(hints)
    hint_overlay = frame.copy()
    cv2.rectangle(hint_overlay, (w - 160, y0 - 8), (w, h - 52), C_BLACK, -1)
    cv2.addWeighted(hint_overlay, 0.45, frame, 0.55, 0, frame)
    for i, hint in enumerate(hints):
        cv2.putText(frame, hint, (w - 154, y0 + i * 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, C_WHITE, 1, cv2.LINE_AA)

    # Recording indicator
    if state.is_recording:
        cv2.putText(frame, "● REC", (14, 86),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, C_RED, 2, cv2.LINE_AA)


# ─── COUNTDOWN ───────────────────────────────────────────────────────────────

def draw_countdown(frame, number):
    h, w = frame.shape[:2]
    text = str(number)

    # Large semi-transparent circle
    overlay = frame.copy()
    cx, cy  = w // 2, h // 2
    cv2.circle(overlay, (cx, cy), 90, C_BLACK, -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

    # Ring
    cv2.circle(frame, (cx, cy), 90, C_CYAN, 3, cv2.LINE_AA)

    # Number
    (tw, th), bl = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 4.5, 6)
    cv2.putText(frame, text,
                (cx - tw // 2, cy + th // 2 + bl // 2),
                cv2.FONT_HERSHEY_SIMPLEX, 4.5, C_WHITE, 6, cv2.LINE_AA)


# ─── GESTURE LABEL ───────────────────────────────────────────────────────────

def draw_gesture_label(frame, gesture):
    h, w  = frame.shape[:2]
    label = GESTURE_EMOJI.get(gesture, gesture)
    if not label:
        return
    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    x = (w - tw) // 2
    y = 100

    overlay = frame.copy()
    cv2.rectangle(overlay, (x - 10, y - th - 6), (x + tw + 10, y + 6),
                  C_BLACK, -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    cv2.putText(frame, label, (x, y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, C_PURPLE, 2, cv2.LINE_AA)


# ─── AUDIO ───────────────────────────────────────────────────────────────────

def play_beep():
    """Cross-platform beep (non-blocking)."""
    def _beep():
        system = platform.system()
        try:
            if system == "Windows":
                import winsound
                winsound.Beep(1000, 200)
            elif system == "Darwin":   # macOS
                import subprocess
                subprocess.run(["afplay", "/System/Library/Sounds/Ping.aiff"],
                               capture_output=True)
            else:                       # Linux
                import subprocess
                # Try paplay, then aplay, then print bell char
                for cmd in [["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"],
                             ["aplay", "-q", "/usr/share/sounds/alsa/Front_Center.wav"]]:
                    result = subprocess.run(cmd, capture_output=True)
                    if result.returncode == 0:
                        break
                else:
                    print("\a", end="", flush=True)
        except Exception:
            print("\a", end="", flush=True)

    threading.Thread(target=_beep, daemon=True).start()
