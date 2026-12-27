"""Minimal dark camera window shared by both GestureGrid scripts."""
import cv2
import numpy as np

# BGR colours
BG = (18, 16, 14)
TEXT = (225, 225, 225)
MUTED = (140, 140, 140)
MINT = (170, 220, 130)
AMBER = (70, 180, 245)
FONT = cv2.FONT_HERSHEY_DUPLEX


def open_window(name):
    # GUI_NORMAL removes the white toolbar and status bar
    cv2.namedWindow(name, cv2.WINDOW_NORMAL | cv2.WINDOW_FREERATIO | cv2.WINDOW_GUI_NORMAL)
    cv2.resizeWindow(name, 960, 540)


def chip(img, text, corner, color=TEXT, scale=0.6):
    """Small dark label. corner: tl, tr, bl or br."""
    (tw, th), _ = cv2.getTextSize(text, FONT, scale, 1)
    h, w = img.shape[:2]
    bw, bh, m = tw + 24, th + 20, 16
    x = m if corner[1] == "l" else w - bw - m
    y = m if corner[0] == "t" else h - bh - m
    x, y = max(x, 0), max(y, 0)
    roi = img[y:y + bh, x:x + bw]
    roi[:] = cv2.addWeighted(roi, 0.25, np.full_like(roi, BG), 0.75, 0)
    cv2.putText(img, text, (x + 12, y + th + 10), FONT, scale, color, 1, cv2.LINE_AA)


def fit(frame, name):
    """Fill the window, keeping aspect ratio, with dark borders."""
    try:
        _, _, ww, wh = cv2.getWindowImageRect(name)
    except cv2.error:
        ww, wh = 0, 0
    h, w = frame.shape[:2]
    if ww <= 0 or wh <= 0:
        ww, wh = w, h
    s = min(ww / w, wh / h)
    nw, nh = max(int(w * s), 1), max(int(h * s), 1)
    canvas = np.full((wh, ww, 3), BG, np.uint8)
    x, y = (ww - nw) // 2, (wh - nh) // 2
    canvas[y:y + nh, x:x + nw] = cv2.resize(frame, (nw, nh))
    return canvas


def show(name, canvas):
    """Display a frame. Returns the key pressed, or None when the user quits."""
    cv2.imshow(name, canvas)
    key = cv2.waitKey(1) & 0xFF
    if key in (ord("q"), 27) or cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) < 1:
        return None
    return key
