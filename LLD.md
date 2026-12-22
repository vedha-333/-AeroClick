# AeroClick · Low-Level Design (LLD)

[Overview](README.md) · [High-level design](HLD.md) · [Product requirements](PRD.md)

This document follows the Windows execution path from a dashboard selection to a mouse event. The controller's state lives in the frame loop in [main.py](main.py). The class diagram shows the collaborators that own persistent state across frames or activity launches.

## Objects and ownership

```mermaid
classDiagram
    class Dashboard {
        +camera
        +level
        +mouse
        +hold
        +launch(mode)
        +wait()
    }
    class Panel {
        +active
        +scroll
        +hover
        +progress
        +update(pinky, point, now)
        +execute(target, keys)
        +toggle()
    }
    class OneEuroFilter {
        +reset()
        +__call__(x, ts)
    }
    class AdaptiveCDGain {
        +get(rx, ry)
        +reset()
    }
    class VelocityTracker {
        +avg
        +update(x, y)
        +reset()
    }
    class Challenge {
        +hits
        +misses
        +target
        +accuracy
        +update(point, now)
        +elapsed(now)
    }
    class ControllerProcess
    class StudioProcess
    Dashboard ..> ControllerProcess : launches
    Dashboard ..> StudioProcess : launches
    ControllerProcess *-- Panel
    ControllerProcess *-- OneEuroFilter
    ControllerProcess *-- AdaptiveCDGain
    ControllerProcess *-- VelocityTracker
    StudioProcess *-- Challenge
    StudioProcess ..> OneEuroFilter : camera mode
```

`ControllerProcess` and `StudioProcess` denote the child processes running [main.py](main.py) and [showcase.py](showcase.py). They are diagram labels. The other nodes correspond to Python classes.

## Launch contract

[dashboard.py](dashboard.py) reads the following settings from `.aeroclick.json`. A missing or invalid configuration falls back to the defaults below.

```json
{
  "camera": 0,
  "level": 1,
  "mouse": false,
  "hold": 1
}
```

| Field | Accepted values | Effect |
| --- | --- | --- |
| `camera` | Integer 0–99 | Camera device index passed to the selected activity |
| `level` | 0, 1, 2 | Low, Medium or High pointer sensitivity |
| `mouse` | Boolean | Enables Studio mouse rehearsal. Virtual Mouse always requires a camera. |
| `hold` | 0, 1, 2 | Index into 0.6, 0.85 and 1.2 seconds for shortcut selection |

`command()` builds a list of arguments for the running Python interpreter. `Dashboard.launch()` adds the selected hold time for the controller. It starts a child in the project folder, hides the dashboard and schedules `wait()` every 200 ms. A second launch is ignored while the child exists. A nonzero child exit restores the dashboard and shows an error.

## One frame through the controller

```mermaid
sequenceDiagram
    participant C as OpenCV camera
    participant V as MediaPipe Hands
    participant A as main.py
    participant P as Laptop panel
    participant W as Windows
    participant H as Preview
    loop Each captured frame
        C->>A: Frame
        A->>V: Mirrored RGB image
        V-->>A: 21 landmarks or no hand
        A->>A: Classify pose and locate fingertips
        A->>P: Update little-finger hold and tile selection
        alt Shortcut panel open
            opt Tile hold completed
                P->>W: Execute selected shortcut once
            end
            P->>H: Draw tiles and hold progress
        else Hand tracked in mouse mode
            A->>A: Vote on recent poses and check controller state
            opt Movement or confirmed action
                A->>W: Move, scroll, click or drag
            end
            A->>H: Show gesture, confidence and action
        else Tracking lost
            A->>A: Clear history and reset motion filters
            A->>H: Show tracking prompt
        end
    end
```

### Classification and voting

1. OpenCV mirrors the image and supplies RGB pixels to MediaPipe Hands. The controller uses a 640 × 480 frame and tracks one hand.
2. `finger_up()` compares a fingertip's distance from wrist 0 with the corresponding middle joint's distance. `detect_gesture()` rejects zero palm length. It divides the distance between thumb tip 4 and index tip 8 by the distance from wrist 0 to landmark 9.
3. A pinch requires a ratio below 0.35 with the other three fingers folded. Pose checks are ordered. A fully closed fist takes precedence over the distance test.
4. `weighted_vote()` sums weights from 1/n for the oldest frame to 1 for the newest across at most eight labels. `gesture_conf()` separately counts the fraction of labels agreeing with the winner.

**Example.** For an oldest-to-newest history of point, point, pinch, the weights sum to 1 for each pose. Python keeps the first maximum, so point wins. Another pinch shifts the totals to 0.75 for point and 1.75 for pinch. The display then shows 50% agreement, even though pinch wins the weighted vote. This percentage measures recent agreement, not a probability from MediaPipe.

### Motion and action gates

The controller maps index tip 8 from the inner camera region to screen coordinates. Margins are 90 pixels horizontally and 70 vertically. Separate gain objects handle pointing and dragging. Two One Euro filters smooth the axes before the coordinates are clipped to the screen.

| Action | Minimum confirmation count | Cooldown |
| --- | ---: | ---: |
| Pinch | 2 | 0.45 s |
| Right click | 4 | 0.55 s |
| Double click | 4 | 0.55 s |
| Browser back | 3 | 0.80 s |

The controller adds two confirmation counts when the five-sample mean fingertip speed exceeds 12 pixels per frame. Gesture-specific release checks, a shared action lock and cooldowns can delay or suppress a trigger. Confirmation counts apply to the voted pose, so they do not predict end-to-end latency.

While pointing, vertical displacement of at least 45 camera pixels can trigger scrolling. The controller applies an 18-pixel dead zone, a 0.35-second cooldown and a 0.60-second reversal delay. The laptop panel can disable scrolling without disabling pointer movement.

## Click and drag lifecycle

```mermaid
stateDiagram-v2
    [*] --> NORMAL
    NORMAL --> DRAG_ARMED : Confirmed pinch
    DRAG_ARMED --> DRAGGING : Confirmed fist within two seconds
    DRAG_ARMED --> NORMAL : Timeout, cancellation or tracking loss
    DRAGGING --> DRAGGING : Move while holding fist
    DRAGGING --> NORMAL : Release confirmed or tracking lost
    NORMAL --> [*] : Quit
    DRAGGING --> [*] : Quit and release mouse button
```

- **NORMAL.** A confirmed pinch attempts one click and arms dragging. The controller blocks the click over its preview, but the arm transition can still occur.
- **DRAG_ARMED.** Two fist confirmations within two seconds trigger `mouseDown`. Returning to pointing, opening the palm, selecting a competing click pose, losing tracking or timing out cancels the armed state.
- **DRAGGING.** Landmark 9 drives motion. The release counter has a threshold of four. Both the missing-hand path and the drag handler can advance it, so this threshold does not guarantee four distinct frames. Cleanup attempts `mouseUp` if the loop exits during a drag.

## Shortcut selection

[Panel.update](laptop.py) receives a little-finger flag, a pointing coordinate or `None`, and a monotonic timestamp. Only the normal mouse state allows entry. Holding the little finger alone for 1.1 seconds toggles the panel once until that pose is released. **M** provides a keyboard alternative.

`tile_at()` maps the pointer to one of nine tiles. A target change resets elapsed time. The panel returns a tile index once when elapsed time reaches the selected hold duration. The caller checks explicitly for `None` because zero is the valid volume-down tile. The controller suppresses mouse output while the panel is active and waits for a point or open palm before resuming.

Media keys and application switching use PyAutoGUI. Brightness uses a separate PowerShell process and Windows monitor management methods. Only one brightness request can be pending. The panel checks completion while rendering and reports unsupported displays.

## Studio and rendering

- [Challenge.update](challenge.py) accepts an in-canvas point or `None`. A point exactly 48 pixels from the target center qualifies. A continuous 0.45-second hold completes one target. The first hit starts timing and the sixth freezes the result.
- An interrupted hold contributes one miss. Accuracy is `hits / (hits + misses)`, or zero before the first attempt. For six hits and two interruptions the result is 75%.
- [Air Canvas](showcase.py) copies the canvas at the beginning of a stroke and before clearing. A bounded deque keeps 15 snapshots. Erasing restores the grid through a mask. Saving encodes the canvas as PNG without the camera preview.
- [Gesture guide](gesture_guide.py) and [live overlay](live_hud.py) cache artwork and blend it over live pixels. The controller selects a single panel, guide or live overlay for each frame.
- The [web client](web/index.html) uses its own JavaScript tracking, timing and drawing routines. Python settings and tests do not automatically change browser behavior.

## Regression checks

Run the [documented test commands](README.md#testing). [Gesture simulations](test_gestures.py) cover classification and action conflicts. [Laptop tests](test_laptop.py) exercise a mocked camera loop, command dispatch and drawing. [Dashboard tests](test_dashboard.py) cover launch arguments and lifecycle. [Challenge tests](test_challenge.py) cover target boundaries and timing. Real device checks are listed in the [PRD](PRD.md#manual-acceptance).
