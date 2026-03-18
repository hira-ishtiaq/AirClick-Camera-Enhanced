"""
filters.py — Image filter library for AirClick Camera Enhanced
Supports: None, Grayscale, Sepia, Cartoon, Neon, Vintage, Sketch, Warm
"""

import cv2
import numpy as np

FILTER_NAMES = [
    "None",
    "Grayscale",
    "Sepia",
    "Cartoon",
    "Neon",
    "Vintage",
    "Sketch",
    "Warm",
]


def _grayscale(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)


def _sepia(frame):
    kernel = np.array([
        [0.272, 0.534, 0.131],
        [0.349, 0.686, 0.168],
        [0.393, 0.769, 0.189],
    ])
    sepia = cv2.transform(frame.astype(np.float64), kernel)
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)
    return sepia


def _cartoon(frame):
    # Edge mask
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur  = cv2.medianBlur(gray, 7)
    edges = cv2.adaptiveThreshold(
        blur, 255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY, 9, 9
    )
    # Colour simplification
    color = cv2.bilateralFilter(frame, 9, 300, 300)
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(color, edges)


def _neon(frame):
    # Amplify edges with a glowing colour effect
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur  = cv2.GaussianBlur(gray, (0, 0), 3)
    edges = cv2.subtract(gray, blur)
    edges = cv2.GaussianBlur(edges, (0, 0), 1)

    # Map edges to bright cyan/magenta
    neon  = np.zeros_like(frame)
    neon[:, :, 0] = np.clip(edges.astype(np.int32) * 3, 0, 255)   # Blue
    neon[:, :, 2] = np.clip(edges.astype(np.int32) * 3, 0, 255)   # Red (magenta)

    dark   = cv2.multiply(frame, np.array([0.3, 0.3, 0.3]))
    result = cv2.add(dark.astype(np.uint8), neon)
    return result


def _vintage(frame):
    # Fade + vignette + warm tones
    faded = cv2.addWeighted(frame, 0.7, np.full_like(frame, 200), 0.3, 0)
    # Warm colour shift
    faded = faded.astype(np.float32)
    faded[:, :, 2] = np.clip(faded[:, :, 2] * 1.2, 0, 255)
    faded[:, :, 0] = np.clip(faded[:, :, 0] * 0.8, 0, 255)
    faded = faded.astype(np.uint8)
    # Vignette
    h, w  = faded.shape[:2]
    Y, X  = np.ogrid[:h, :w]
    cx, cy = w // 2, h // 2
    mask  = 1 - np.sqrt(((X - cx) / cx) ** 2 + ((Y - cy) / cy) ** 2)
    mask  = np.clip(mask, 0, 1)
    mask  = (mask * 255).astype(np.uint8)
    mask  = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    return cv2.multiply(faded, mask, scale=1 / 255)


def _sketch(frame):
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    inv   = cv2.bitwise_not(gray)
    blur  = cv2.GaussianBlur(inv, (21, 21), 0)
    blend = cv2.divide(gray, 255 - blur, scale=256)
    return cv2.cvtColor(blend, cv2.COLOR_GRAY2BGR)


def _warm(frame):
    warm = frame.copy().astype(np.float32)
    warm[:, :, 2] = np.clip(warm[:, :, 2] * 1.15, 0, 255)   # Red↑
    warm[:, :, 1] = np.clip(warm[:, :, 1] * 1.05, 0, 255)   # Green slight↑
    warm[:, :, 0] = np.clip(warm[:, :, 0] * 0.85, 0, 255)   # Blue↓
    return warm.astype(np.uint8)


_FILTER_FNS = [
    lambda f: f,    # None
    _grayscale,
    _sepia,
    _cartoon,
    _neon,
    _vintage,
    _sketch,
    _warm,
]


def apply_filter(frame: np.ndarray, index: int) -> np.ndarray:
    """Apply filter by index. Silently returns original on error."""
    try:
        fn = _FILTER_FNS[index % len(_FILTER_FNS)]
        return fn(frame)
    except Exception as e:
        print(f"[WARN] Filter error: {e}")
        return frame
