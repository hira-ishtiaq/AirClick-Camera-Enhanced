# 📸 AirClick Camera — Enhanced Edition

> **AI-powered gesture selfie app** with multi-gesture control, 7 real-time filters,
> video recording, cross-platform audio, and a live HUD overlay.

Built with **OpenCV** + **MediaPipe** — runs locally or in Google Colab.

---

## ✨ What's New vs the Original

| Feature | Original | Enhanced |
|---|---|---|
| Gestures | ✌️ only | ✌️ 👍 ✊ 🖐 🤙 (5 gestures) |
| Filters | 3 basic | 7 filters incl. Cartoon, Neon, Sketch |
| Video recording | ❌ | ✅ toggle with 👍 |
| HUD overlay | ❌ | ✅ with cheat-sheet |
| Cross-platform audio | Windows only | Windows / macOS / Linux |
| Keyboard shortcuts | ❌ | F = filter, H = hud, Q = quit |
| Filter preview on screen | ❌ | ✅ |
| Gesture hold debounce | ❌ | ✅ (prevents accidental triggers) |

---

## 🤌 Gesture Reference

| Gesture | Action |
|---|---|
| ✌️ Peace sign | Countdown → take selfie |
| 👍 Thumbs up | Start / Stop video recording |
| ✊ Fist | Cycle to next filter |
| 🖐 Open palm | Toggle HUD overlay |
| 🤙 Shaka (pinky + thumb) | Quit the app |

---

## 🎨 Filters

1. **None** — raw camera feed
2. **Grayscale** — black & white
3. **Sepia** — warm brown tone
4. **Cartoon** — edge-detection + bilateral colour
5. **Neon** — dark background with glowing edges
6. **Vintage** — faded + vignette + warm shift
7. **Sketch** — pencil drawing effect
8. **Warm** — red/orange colour boost

---

## ⚙️ Installation

```bash
# Clone the repo
git clone https://github.com/your-username/AirClick-Camera-Enhanced
cd AirClick-Camera-Enhanced

# Create virtual environment (recommended)
python -m venv .venv

# Activate
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## ▶️ Run

```bash
python selfie_app.py
```

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|---|---|
| `F` | Cycle filter |
| `H` | Toggle HUD |
| `Q` / `Esc` | Quit |

---

## 📁 Output Files

All captures are saved in the `captures/` folder:

- `selfie_YYYYMMDD_HHMMSS.jpg` — original frame
- `filtered_selfie_YYYYMMDD_HHMMSS.jpg` — with active filter applied
- `video_YYYYMMDD_HHMMSS.avi` — recorded video

---

## 🛠 Configuration

Open `selfie_app.py` and adjust the config block at the top:

```python
DELAY_SECONDS     = 3       # countdown seconds before capture
FRAME_SKIP        = 2       # process hand every N frames (lower = more CPU)
RESOLUTION        = (1280, 720)
MODEL_COMPLEXITY  = 0       # 0 fast  |  1 balanced  |  2 accurate
GESTURE_HOLD_FRAMES = 8     # frames to hold gesture before triggering
```

---

## 📂 Project Structure

```
AirClick-Camera-Enhanced/
├── selfie_app.py      # Main app & gesture handling
├── filters.py         # All image filter functions
├── utils.py           # HUD drawing, countdown, audio
├── requirements.txt
├── captures/          # Auto-created output folder
└── README.md
```

---

## 🙏 Credits

Original concept by [@tubakhxn](https://github.com/tubakhxn) — enhanced and extended.

MIT License — free to use, fork, and remix with credit.
