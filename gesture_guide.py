"""Compact, translucent guide along the left edge of the camera preview."""
from functools import lru_cache
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MINT = "#80efda"
WHITE = "#fafcff"
SOFT = "#c8d3dd"
WIDTH, HEIGHT = 260, 342
ROWS = (
    ("POINT", "Point", "Move / scroll"),
    ("PINCH", "Pinch", "Left click"),
    ("RIGHT CLICK", "2 fingers", "Right click"),
    ("DOUBLE CLICK", "3 fingers", "Double click"),
    ("FOUR FINGERS", "4 fingers", "Go back"),
    ("DRAGGING", "Pinch + fist", "Drag"),
    ("OPEN PALM", "Open palm", "Pause"),
    ("FIST", "Fist", "Idle"),
)
GESTURES = tuple(row[0] for row in ROWS)


@lru_cache(maxsize=6)
def font(size, bold=False):
    folder = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    try:
        return ImageFont.truetype(str(folder / ("segoeuib.ttf" if bold else "segoeui.ttf")), size*2)
    except OSError:
        return ImageFont.load_default(size=size*2)


def rounded_mask(bounds, radius):
    mask = Image.new("L", (WIDTH*2, HEIGHT*2))
    ImageDraw.Draw(mask).rounded_rectangle(tuple(2*i for i in bounds), radius*2, 255)
    return np.asarray(mask.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS))


@lru_cache(maxsize=1)
def glass():
    """Build the highlights once. Only the camera beneath the glass changes."""
    y, x = np.indices((HEIGHT, WIDTH), dtype=np.float32)

    def light(cx, cy, rx, ry):
        return np.exp(-((x-cx)/rx)**2 - ((y-cy)/ry)**2)

    mask = rounded_mask((0, 0, WIDTH-1, HEIGHT-1), 17)
    inner = rounded_mask((1.4, 1.4, WIDTH-2.4, HEIGHT-2.4), 16)
    edge = cv2.subtract(mask, inner).astype(np.float32)/255
    sheen = light(29, 14, 130, 144) + .25*light(231, 322, 110, 74)
    lights = (light(83, 0, 35, 7) + light(0, 122, 6, 51)
              + light(258, 216, 6, 46) + light(183, 341, 40, 7))
    surface = (np.array([68, 54, 42], np.float32)
               + sheen[..., None]*np.array([34, 39, 39], np.float32)
               + edge[..., None]*(40 + 36*sheen[..., None])
               + (lights*(47 + 82*edge))[..., None]*np.array([.88, 1, .34], np.float32))
    return np.clip(surface, 0, 255).astype(np.uint8), mask


@lru_cache(maxsize=9)
def layout(gesture):
    surface, mask = glass()
    tint = surface.copy()
    image = Image.new("RGBA", (WIDTH*2, HEIGHT*2))
    d = ImageDraw.Draw(image)

    def text(x, y, value, face, color, anchor="lm"):
        d.text((x*2, y*2), value, font=face, fill=color, anchor=anchor)

    text(18, 26, "Gestures", font(20, True), WHITE)
    text(WIDTH-18, 27, "Space to skip", font(14), SOFT, "rm")
    for i, (key, pose, action) in enumerate(ROWS):
        y = 66 + i*29.3
        active = key == gesture
        if active:
            band = rounded_mask((8, y-13, WIDTH-9, y+14), 7)
            inner = rounded_mask((9, y-12, WIDTH-10, y+13), 6)
            glow = cv2.GaussianBlur(band, (0, 0), 6)
            edge = cv2.subtract(band, inner)
            strength = ((.12*band + .24*edge + .14*glow)/255).astype(np.float32)
            accent = np.full_like(tint, (209, 229, 72))
            tint = cv2.blendLinear(tint, accent, 1-strength, strength)
        text(18, y, pose, font(16, True), MINT if active else WHITE)
        text(WIDTH-18, y, action, font(16), MINT if active else SOFT, "rm")
    for y in (46, 288):
        d.line((36, 2*y, 2*WIDTH-36, 2*y), fill=(184, 221, 235, 105), width=2)
    text(18, 314, "Little finger  1.1s", font(14), SOFT)
    text(WIDTH-18, 314, "Laptop menu", font(14), WHITE, "rm")
    rgba = np.asarray(image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS))
    return tint, mask, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR), rgba[:, :, 3].astype(np.float32)/255


def draw_guide(frame, remaining, duration, gesture="NO HAND"):
    if remaining <= 0 or duration <= 0:
        return
    tint, mask, letters, opacity = layout(gesture if gesture in GESTURES else None)
    h, w = frame.shape[:2]
    scale = min(w/640, h/480)
    size = max(1, round(WIDTH*scale)), max(1, round(HEIGHT*scale))
    x, y = round(5*scale), (h-size[1])//2
    region = frame[y:y+size[1], x:x+size[0]]

    # Downsample only the panel area for a soft, inexpensive live backdrop.
    blur = cv2.resize(region, (43, 57), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(blur, (5, 5), 1.35), (WIDTH, HEIGHT))
    panel = cv2.addWeighted(blur, .33, tint, .67, 0)
    panel = cv2.blendLinear(panel, letters, 1-opacity, opacity)
    end = 19 + round((WIDTH-38)*min(1, remaining/duration))
    bar = np.zeros((25, WIDTH), np.uint8)
    cv2.line(bar, (19, 12), (end, 12), 255, 2, cv2.LINE_AA)
    halo = cv2.GaussianBlur(bar, (21, 21), 4)
    panel[34:59] = cv2.add(panel[34:59], cv2.merge((halo//3, halo//3, halo//8)))
    cv2.line(panel, (19, 46), (end, 46), (213, 231, 123), 2, cv2.LINE_AA)
    if size != (WIDTH, HEIGHT):
        panel = cv2.resize(panel, size)
        mask = cv2.resize(mask, size)
    alpha = mask.astype(np.float32) * (min(1., remaining / .45) / 255)
    cv2.blendLinear(region, panel, 1.0-alpha, alpha, dst=region)
