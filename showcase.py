"""AeroClick showcase. Run with --mouse for a camera-free rehearsal."""
import argparse
import math
import time
from pathlib import Path
from collections import deque
from contextlib import ExitStack

import cv2 as cv
import numpy as np

from challenge import Challenge, RADIUS, TARGETS

TITLE = "AeroClick | Studio"
W, H = 790, 500
BG, PANEL = (25, 17, 14), (41, 30, 25)
WHITE, MUTED = (249, 247, 239), (190, 168, 147)
MINT, GOLD, LILAC = (180, 248, 90), (90, 201, 255), (255, 151, 192)
AA = cv.LINE_AA
COLORS = (MINT, GOLD, LILAC)


def label(img, value, x, y, size=.55, color=WHITE, weight=1):
    cv.putText(img, value, (x, y), cv.FONT_HERSHEY_SIMPLEX, size, color, weight, AA)


def camera(stack, index):
    import mediapipe as mp
    from main import OneEuroFilter, detect_gesture

    cap = cv.VideoCapture(index, cv.CAP_DSHOW)
    stack.callback(cap.release)
    if not cap.isOpened():
        raise RuntimeError("Camera unavailable. Try --camera 1 or --mouse.")
    cap.set(cv.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, 480)
    api = mp.solutions.hands
    hands = stack.enter_context(api.Hands(max_num_hands=1, min_detection_confidence=.7))
    fx, fy = OneEuroFilter(), OneEuroFilter()

    def read():
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError("Camera feed lost. Restart or use --mouse.")
        frame = cv.flip(frame, 1)
        result = hands.process(cv.cvtColor(frame, cv.COLOR_BGR2RGB))
        if not result.multi_hand_landmarks:
            fx.reset()
            fy.reset()
            return None, "NO HAND", frame
        hand = result.multi_hand_landmarks[0]
        mp.solutions.drawing_utils.draw_landmarks(frame, hand, api.HAND_CONNECTIONS)
        tip = hand.landmark[8]
        now = time.monotonic()
        x = fx(np.interp(tip.x, [.14, .86], [0, W - 1]), now)
        y = fy(np.interp(tip.y, [.14, .86], [0, H - 1]), now)
        return (int(x), int(y)), detect_gesture(hand.landmark), frame

    return read


def run(args, stack):
    read = None if args.mouse else camera(stack, args.camera)
    cv.namedWindow(TITLE, cv.WINDOW_NORMAL | cv.WINDOW_KEEPRATIO)
    stack.callback(cv.destroyAllWindows)
    cv.resizeWindow(TITLE, 1152, 680)
    mouse = [None, "NO HAND", None]

    def move(event, x, y, flags, data):
        x, y = x - 32, y - 94
        mouse[0] = (x, y) if 0 <= x < W and 0 <= y < H else None
        mouse[1] = "POINT" if mouse[0] else "NO HAND"
        if mouse[0] and flags & cv.EVENT_FLAG_LBUTTON:
            mouse[1] = "PINCH"

    if args.mouse:
        cv.setMouseCallback(TITLE, move)

    grid = np.full((H, W, 3), PANEL, np.uint8)
    grid[10::22, 10::22] = (96, 76, 64)
    paint = grid.copy()
    undo = deque(maxlen=15)
    erase = False
    notice, until = "", 0
    game = Challenge()
    trail = deque(maxlen=12)
    previous = best = burst = None
    art = getattr(args, "ink", False)
    full = False
    preview = not args.mouse
    color = 0
    times = deque(maxlen=30)

    while True:
        point, pose, feed = read() if read else mouse
        now = time.monotonic()
        times.append(now)
        fps = (len(times) - 1) / max(.001, now - times[0])
        screen = np.full((680, 1152, 3), BG, np.uint8)
        label(screen, "AeroClick", 32, 58, 1.15, WHITE, 3)
        label(screen, "STUDIO   /   " + ("AIR CANVAS" if art else "PRECISION"), 245, 55, .63, MINT, 2)
        label(screen, "MOUSE REHEARSAL" if args.mouse else "LIVE TRACKING", 850, 54, .56, GOLD)
        board = screen[94:94 + H, 32:32 + W]
        if art:
            drawing = point is not None and pose == "PINCH"
            if drawing:
                if previous is None:
                    undo.append(paint.copy())
                if erase:
                    mask = np.zeros((H, W), np.uint8)
                    cv.line(mask, previous or point, point, 255, 34)
                    cv.copyTo(grid, mask, paint)
                else:
                    cv.line(paint, previous or point, point, COLORS[color], 6, AA)
            previous = point if drawing else None
            board[:] = paint
            hint = "Pinch to draw. Release to lift."
        else:
            board[:] = grid
            target = game.target
            progress = game.update(point if pose == "POINT" else None, now)
            if target != game.target:
                burst = (target, now)
                if game.finish is not None:
                    best = min(best or math.inf, game.elapsed(now))
            if burst and now - burst[1] < .35:
                for i in range(16):
                    r = 42 + 170 * (now - burst[1])
                    x, y = burst[0]
                    cv.circle(board, (int(x+r*math.cos(i*math.pi/8)),
                                      int(y+r*math.sin(i*math.pi/8))), 3, GOLD, -1, AA)
            hint = "Point at the ring and hold still."
            if game.target:
                p = game.target
                cv.circle(board, p, RADIUS + int(7 + 4*math.sin(5*now)), (94, 95, 53), 1, AA)
                cv.circle(board, p, RADIUS, MINT, 2, AA)
                cv.ellipse(board, p, (RADIUS, RADIUS), -90, 0, 360*progress, GOLD, 8, AA)
                label(board, str(game.hits + 1), p[0]-11, p[1]+12, 1, WHITE, 2)
                label(board, f"{game.hits} / {len(TARGETS)}", 26, 43, .75, MINT, 2)
                label(board, f"{game.elapsed(now):05.2f} s", 635, 43, .75, WHITE, 2)
            else:
                label(board, "Sequence complete", 127, 189, 1.45, MINT, 3)
                label(board, f"{game.elapsed(now):.2f} seconds", 214, 267, 1.15, WHITE, 2)
                label(board, "R  /  Play again", 273, 342, .8, GOLD, 2)
                hint = "Try Air Canvas with 2."

        if point:
            trail.append(point)
            if not art:
                for i, pos in enumerate(trail):
                    cv.circle(board, pos, 1 + i//2, LILAC, -1, AA)
            cv.circle(board, point, 17 if art and erase else 13, WHITE, 2, AA)
            cv.circle(board, point, 5, COLORS[color] if art else LILAC, -1, AA)
        else:
            trail.clear()

        screen[94:594, 850:1120] = PANEL
        if preview and feed is not None:
            screen[94:296, 850:1120] = cv.resize(feed, (270, 202))
        else:
            label(screen, "MOUSE INPUT" if args.mouse else "PREVIEW OFF", 904, 199, .66, MUTED)
        label(screen, "GESTURE", 869, 332, .48, MUTED)
        label(screen, pose, 869, 366, .76, MINT if point else GOLD, 2)
        label(screen, f"{fps:.0f} FPS", 869, 399, .54, MUTED)
        if art:
            for i, ink in enumerate(COLORS):
                cv.circle(screen, (897 + 52*i, 455), 15, ink, -1, AA)
                if i == color:
                    cv.circle(screen, (897 + 52*i, 455), 21, WHITE, 2, AA)
            label(screen, "E  Pen" if erase else "E  Eraser", 869, 506, .56, GOLD if erase else WHITE)
            label(screen, "C  Color     Z  Undo", 869, 537, .54)
            label(screen, "S  Save      R  Clear", 869, 568, .54)
        else:
            label(screen, f"Hold accuracy   {game.accuracy:.0%}", 869, 434, .5, MINT)
            label(screen, "SESSION BEST", 869, 465, .5, MUTED)
            label(screen, f"{best:.2f} s" if best is not None else "--", 869, 514, 1, GOLD, 2)
            label(screen, "R  Restart", 869, 561)
        if args.mouse:
            hint = "Hold left button to draw." if art else "Hover on the ring to score."
        if art and erase:
            hint = "Drag to erase." if args.mouse else "Pinch to erase."
        if now < until:
            hint = notice
        label(screen, hint, 32, 644, .62, WHITE, 2)
        label(screen, "1 Targets   2 Draw   F Fullscreen   Q Quit" + ("" if args.mouse else "   V Preview"),
              548, 644, .53, MUTED)
        cv.imshow(TITLE, screen)
        key = cv.waitKey(15 if args.mouse else 1) & 255
        if key in (27, ord("q")) or cv.getWindowProperty(TITLE, cv.WND_PROP_VISIBLE) < 1:
            break
        if key in (ord("1"), ord("2"), ord("r")):
            art = key == ord("2") or (key == ord("r") and art)
            if not art:
                game = Challenge()
                burst = None
            elif key == ord("r"):
                undo.append(paint.copy())
                paint[:] = grid
            previous = None
            trail.clear()
        elif key == ord("c") and art:
            color = (color + 1) % len(COLORS)
            erase = False
            previous = None
        elif key == ord("e") and art:
            erase = not erase
            previous = None
        elif key == ord("z") and art and undo:
            paint = undo.pop()
            previous = None
        elif key == ord("s") and art:
            folder = Path(__file__).resolve().parent / "drawings"
            try:
                folder.mkdir(exist_ok=True)
                name = folder / f"canvas-{time.time_ns()}.png"
                name.write_bytes(cv.imencode(".png", paint)[1].tobytes())
                notice = "Saved PNG in drawings folder"
            except (OSError, cv.error):
                notice = "Could not save drawing"
            until = now + 3
        elif key == ord("v") and not args.mouse:
            preview = not preview
        elif key == ord("f"):
            full = not full
            cv.setWindowProperty(TITLE, cv.WND_PROP_FULLSCREEN,
                                 cv.WINDOW_FULLSCREEN if full else cv.WINDOW_NORMAL)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mouse", action="store_true")
    parser.add_argument("--ink", action="store_true", help="Open directly in Air Canvas")
    parser.add_argument("--camera", type=int, default=0)
    with ExitStack() as resources:
        run(parser.parse_args(), resources)
