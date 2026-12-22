"""Live AeroClick overlay. Keep the central tracking area free of panels."""
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from gesture_guide import MINT, SOFT, WHITE, ROWS, font

TEAL = (218, 239, 128)
NAMES = {key: pose for key, pose, _ in ROWS}


@lru_cache(maxsize=6)
def surface(w, h):
    mask = Image.new("L", (w*2, h*2))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w*2-1, h*2-1), 28, fill=255)
    alpha = np.asarray(mask.resize((w, h), Image.Resampling.LANCZOS), np.float32)/255
    border = alpha - cv2.erode(alpha, np.ones((3, 3), np.uint8), borderValue=0)
    y, x = np.indices((h, w), dtype=np.float32)
    sheen = np.exp(-((x-w*.2)/95)**2 - (y/35)**2)
    glow = np.exp(-((x-w*.19)/48)**2 - (y/4)**2)
    glow += np.exp(-((x-w*.78)/65)**2 - ((y-h)/5)**2)
    tint = np.array([56, 43, 30], np.float32) + (sheen*24 + border*43)[..., None]
    tint += ((36+68*border)*glow)[..., None]*np.array([.91, 1, .3], np.float32)
    return tint.astype(np.uint8), alpha


def glass(frame, x, y, w, h):
    region = frame[y:y+h, x:x+w]
    tint, alpha = surface(w, h)
    blur = cv2.resize(region, (w//6, h//6), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(blur, (5, 5), 1.25), (w, h))
    panel = cv2.addWeighted(blur, .30, tint, .70, 0)
    cv2.blendLinear(region, panel, 1-alpha, alpha, dst=region)
    return region


@lru_cache(maxsize=256)
def glyph(value, size, bold, color):
    face = font(size, bold)
    w = int(face.getlength(value)/2)+4
    h = size*2
    im = Image.new("RGBA", (2*w, 2*h))
    ImageDraw.Draw(im).text((4, h), value, font=face, fill=color, anchor="lm")
    rgba = np.asarray(im.resize((w, h), Image.Resampling.LANCZOS))
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR), rgba[:, :, 3].astype(np.float32)/255


def text(panel, value, x, y, size=15, color=WHITE, bold=False, right=False):
    letters, alpha = glyph(value, size, bold, color)
    h, w = alpha.shape
    if right:
        x -= w
    area = panel[y-h//2:y-h//2+h, x:x+w]
    cv2.blendLinear(area, letters, 1-alpha, alpha, dst=area)


def draw_live(frame, tracking, gesture, status, action, fps, sensitivity,
              confidence, speed, state, margins):
    h, w = frame.shape[:2]
    mx, my = margins
    tracked = tracking == "ACTIVE"
    accent = TEAL if tracked else (213, 211, 206)
    for x, dx in ((mx, 1), (w-mx, -1)):
        for y, dy in ((my, 1), (h-my, -1)):
            points = np.array([(x, y+dy*15), (x, y), (x+dx*15, y)], np.int32)
            cv2.polylines(frame, [points], False, (54, 49, 42), 3, cv2.LINE_AA)
            cv2.polylines(frame, [points], False, accent, 1, cv2.LINE_AA)

    top = glass(frame, 12, 10, w-24, 50)
    cv2.fillPoly(top, [np.array([(17, 13), (20, 35), (26, 29), (31, 38),
                                (36, 35), (30, 26), (39, 24)], np.int32)], TEAL, cv2.LINE_AA)
    text(top, "AeroClick", 45, 24, 21, WHITE, True)
    for x in (160, 384):
        cv2.line(top, (x, 12), (x, 37), (110, 97, 84), 1)
    cv2.circle(top, (178, 24), 4, accent, -1, cv2.LINE_AA)
    if tracked:
        pose = NAMES.get(gesture, "Tracking")
        if state == "DRAGGING":
            pose = "Dragging"
        elif state == "DRAG_ARMED":
            pose = "Ready to drag"
        elif status == "BLOCKED":
            pose = "Blocked"
        elif gesture == "OPEN PALM":
            pose = "Paused"
        text(top, pose, 189, 18, 16, MINT, True)
        value = int(np.clip(confidence*100, 0, 100))
        text(top, f"{value}%", 371, 18, 13, SOFT, right=True)
        cv2.line(top, (192, 35), (369, 35), (105, 90, 71), 2, cv2.LINE_AA)
        if value:
            cv2.line(top, (192, 35), (192+round(177*value/100), 35), TEAL, 2, cv2.LINE_AA)
    else:
        text(top, "Show your hand", 189, 24, 16, WHITE, True)

    text(top, "Sensitivity", 399, 24, 14, SOFT)
    text(top, sensitivity, 475, 24, 14, WHITE, True)
    text(top, f"{min(999, round(fps))} fps", 603, 24, 14, MINT, True, True)

    if action and action != "NONE":
        toast = glass(frame, w//2-81, 73, 162, 38)
        title = action.title()
        width = glyph(title, 16, True, MINT)[0].shape[1]
        text(toast, title, (162-width)//2, 18, 16, MINT, True)

    bottom = glass(frame, 12, h-58, w-24, 46)
    for pos, key, desc in ((16, "H", "Gestures"), (156, "M", "Laptop controls"),
                           (361, "+ / -", "Sensitivity"), (535, "Q", "Exit")):
        span = 44 if key == "+ / -" else 26
        cv2.rectangle(bottom, (pos, 10), (pos+span, 36), (90, 85, 52), -1)
        width = glyph(key, 14, True, MINT)[0].shape[1]
        text(bottom, key, pos+(span-width)//2, 22, 14, MINT, True)
        text(bottom, desc, pos+span+6, 22)
