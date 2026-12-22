<div align="center">

# AeroClick

**Control your Windows laptop with a webcam and one hand.**

[![Try the demo](https://img.shields.io/badge/Live_demo-Play_now-C3FB67?style=for-the-badge&logo=googlechrome&logoColor=white)](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](requirements.txt)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Hands-775BD3?style=for-the-badge)](https://github.com/google-ai-edge/mediapipe)
[![License](https://img.shields.io/badge/License-MIT-30323C?style=for-the-badge)](LICENSE)

[![AeroClick Studio — Point, hold, draw in midair](studio.svg)](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html)

[**Launch live demo ↗**](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html) · [**Windows setup**](#windows-setup) · [**Architecture**](#architecture)

[**Product requirements (PRD)**](PRD.md) · [**High-level design (HLD)**](HLD.md) · [**Low-level design (LLD)**](LLD.md)

[Gestures](#desktop-gestures) · [Laptop controls](#laptop-controls) · [Project map](#project-map) · [Testing](#testing) · [Troubleshooting](#troubleshooting)

</div>

Point to move the Windows cursor, pinch to click and close your fist after a pinch to drag. Hold up your little finger to open the laptop controls for volume, brightness, media playback and window switching.

| Mode | What you can do | Input |
| --- | --- | --- |
| [Virtual Mouse](main.py) | Control the Windows desktop and other apps | Webcam |
| [Windows Studio](showcase.py) | Draw, erase, undo, export PNGs and measure target accuracy | Webcam or mouse |
| [Live browser demo](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html) | Try Precision and Air ink inside the page | Webcam, mouse or touch |

## Live demo

**[Open AeroClick Studio in your browser](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html)** to try hand tracking without installing Python. The demo controls the canvas only. For system-wide mouse control, use the [Windows app](#windows-setup).

1. **Get a baseline.** In **Precision**, hover over the first ring or press and hold for 0.45 seconds. The first hit starts the clock. The sixth stops it.
2. **Try the same course hands-free.** Select **Enable camera** and allow webcam access. Raise your index finger until the input label reads **Point**. Restart the round and compare your time with your session best.
3. **Write your initials.** Switch to **Air ink**, choose a color and pinch your thumb and index finger together. Separate them to lift the pen. With a mouse or touchscreen, drag to draw.

> [!TIP]
> The preview host may ask you to confirm the repository path before opening the demo. Look for `vedha-333/-AeroClick`.

**Camera privacy.** The browser loads MediaPipe and the hand model when you enable the camera. It processes frames in the tab without uploading video. Choose **Stop camera** to release the webcam. Mouse and touch work without camera access.

## Windows setup

Install [Python 3.12](https://www.python.org/downloads/windows/) on Windows. [Download the desktop project](https://github.com/vedha-333/-AeroClick/archive/refs/heads/main.zip), extract the ZIP and open PowerShell in the folder containing [dashboard.py](dashboard.py) and [requirements.txt](requirements.txt). Virtual Mouse requires a webcam. Studio also works with a mouse.

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe dashboard.py
```

### Open the desktop dashboard

Double-click **Start AeroClick.cmd** in the project folder or run `.\venv\Scripts\python.exe dashboard.py`.
Select **Virtual Mouse** to control Windows, or practice in **Air Canvas** and **Precision Challenge**.
Open **Settings** to select the camera number, Virtual Mouse sensitivity and Studio input.
Choose **Mouse rehearsal** to practice either Studio activity without opening the camera.
The dashboard stores preferences in a local, ignored `.aeroclick.json` file.
Use **Gesture guide** to browse the controls. Focus the activity window and press **Esc** or **Q** to return.

## Desktop gestures

Close Studio first so the controller can use the webcam. Open a blank document or another place to practice, then run the following command.

```powershell
.\venv\Scripts\python.exe main.py
```

> [!IMPORTANT]
> The controller can click and type shortcuts in the active application. It disables PyAutoGUI’s corner fail-safe. Keep your keyboard nearby. Show an open palm to pause, then focus the AeroClick window and press **Q** to quit.

| Action | Gesture |
| --- | --- |
| Move | Extend only your index finger and move its tip. |
| Scroll | Keep pointing and move vertically over the window you want to scroll. |
| Left-click | Pinch your thumb and index finger, then release. |
| Right-click | Extend your index and middle fingers. |
| Double-click | Extend your index, middle and ring fingers. |
| Go back | Raise four fingers with your thumb tucked. This sends **Alt + Left**. |
| Drag and drop | Pinch, then close your hand into a fist within two seconds. Move your fist and open your hand to release. |
| Pause | Spread all five fingers, including your thumb. |

The translucent guide highlights the recognized gesture. Desktop controls stay live while it is visible. Focus the preview and press **H** to replay the guide, **Space** to skip it or **+** and **−** to change sensitivity. Return to pointing between clicks.

### Laptop controls

Raise just your little finger for **1.1 seconds** or press **M** in the preview.
The shortcut panel suspends pointer movement. Point inside a tile until the progress bar fills.
Move off the tile before repeating. Adjust the hold time in dashboard settings.

| Tile | Result |
| --- | --- |
| Volume − / + | Sends two volume steps |
| Play / pause | Toggles the active media session |
| Dimmer / Brighter | Changes brightness by ten percentage points on supported internal displays |
| Switch app | Sends Alt + Tab |
| Minimize | Minimizes the foreground application when another app has focus |
| Scroll | Toggles vertical scrolling while pointing |
| Back to mouse | Returns to pointer control |

## Windows Studio

Start Studio from the dashboard or run it directly.

```powershell
.\venv\Scripts\python.exe showcase.py
```

Add `--mouse` to rehearse without opening the webcam, or `--camera 1` to use a second camera.

<details>
<summary><strong>Windows Studio keyboard shortcuts</strong></summary>

| Key | Windows Studio action |
| --- | --- |
| **1** | Start a fresh Precision round |
| **2** | Switch to Air Canvas |
| **C** | Cycle ink colors |
| **E** | Toggle the eraser in Air Canvas |
| **Z** | Undo the last stroke, erasure or clear operation (up to 15 steps) |
| **S** | Save the canvas as a PNG in the local `drawings` folder |
| **R** | Restart the challenge or clear the canvas |
| **F** | Toggle fullscreen |
| **V** | Hide or show the camera preview. Tracking continues while hidden. |
| **Q** or **Esc** | Exit Studio and release the camera |

The best time lasts for the current session. Hold accuracy is the percentage of completed target holds among completed and interrupted attempts. Leaving a target early or losing tracking mid-hold counts as one interruption.

</details>

## Architecture

| Document | What it covers |
| --- | --- |
| [PRD.md](PRD.md) | User journeys, feature priorities and acceptance checks |
| [HLD.md](HLD.md) | System boundaries, activity lifecycle, data ownership and deployment |
| [LLD.md](LLD.md) | Class diagram, frame processing, gesture thresholds and drag states |

AeroClick has two entry points. The Windows dashboard starts one Python activity at a time. The browser demo runs independently in a tab. Only the Windows controller can send input to other applications.

### High-level design (HLD)

```mermaid
flowchart TB
    subgraph Desktop["Windows desktop"]
        UI["Dashboard · Tkinter"] -->|Launch| VM["Virtual Mouse"]
        UI -->|Launch| ST["Windows Studio"]
        UI <-->|Preferences| CFG[".aeroclick.json"]
        CAM["Webcam"] --> CV["OpenCV + MediaPipe Hands"]
        CV -->|Hand landmarks| VM
        CV -->|Hand landmarks| ST
        M["Mouse rehearsal"] --> ST
        VM --> OUT["Pointer, clicks and laptop shortcuts"]
        OUT --> OS["Windows and active applications"]
        VM --> VIEW["Live overlay and gesture guide"]
        ST --> GAME["Precision Challenge"]
        ST --> ART["Air Canvas"]
        ART -->|Save| PNG["Local PNG"]
    end
    subgraph Browser["Web Studio"]
        WC["Optional webcam"] --> MP["MediaPipe Hand Landmarker"]
        MP --> JS["JavaScript input handling"]
        PTR["Mouse or touch"] --> JS
        JS --> HTML["HTML canvas · Precision and Air ink"]
    end
```

**Process boundaries.** [Dashboard.launch](dashboard.py) starts the selected activity with the current Python interpreter and hides the dashboard. `Dashboard.wait` polls the child process and restores the dashboard when it exits. The activity owns its camera and OpenCV windows. The two Windows activities share tracking code, but each opens its own camera session.

**Data and privacy.** Windows stores preferences in `.aeroclick.json` and saves drawings to `drawings/` only when requested. Challenge scores and undo history live in memory. The browser fetches MediaPipe and the model on demand, then runs inference locally. Neither version requires an AeroClick backend, account or database.

### Low-level design (LLD)

#### From a camera frame to a desktop action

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

| Responsibility | Implementation | Decision |
| --- | --- | --- |
| Pose classification | [`detect_gesture`](main.py) | Compare fingertip and joint distances from the wrist. A pinch requires the thumb–index gap to be below 35% of palm length and the other fingers to be curled. |
| Gesture stability | [`weighted_vote` and `gesture_conf`](main.py) | Give newer frames more weight in an eight-frame history. The displayed percentage is the fraction of recent labels matching the winning pose. |
| Pointer movement | [`AdaptiveCDGain` and `OneEuroFilter`](main.py) | Map index tip 8 into screen coordinates, adjust gain for motion speed, then smooth each axis. Dragging uses landmark 9 at the base of the middle finger. |
| Action confirmation | [`VelocityTracker` and `main`](main.py) | Require extra confirmation during fast movement. A lock and release checks prevent a held pose from firing repeatedly. |
| Laptop shortcuts | [`Panel.update` and `Panel.execute`](laptop.py) | A 1.1-second little-finger hold toggles the panel. A tile fires once after the configured hold of 0.6, 0.85 or 1.2 seconds. Moving off the tile resets its progress. |
| Visual feedback | [`draw_live`](live_hud.py) and [`draw_guide`](gesture_guide.py) | Draw tracking status, confidence and action feedback over the camera frame. **H** replays the guide while controls stay active. |
| Studio activities | [`run`](showcase.py) and [`Challenge.update`](challenge.py) | Route the pointer to an ink stroke or a timed target. An interrupted hold resets that target and counts as a missed attempt. |
| Web input | [`track`, `pointer`, `input` and `render`](web/index.html) | Translate hand landmarks or pointer events into canvas coordinates. The browser implements its own drawing and timing logic. |

#### Click and drag state machine

A confirmed pinch sends a left click when the pointer is outside the controller window. It also opens a two-second window for starting a drag. A fist by itself leaves the controller idle.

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

The controller sends `mouseDown` when the fist is confirmed. It sends `mouseUp` when the drag ends and also attempts to release a held button during shutdown. The shortcut panel is separate from these drag states and opens only from `NORMAL`.

## Project map

```text
AeroClick/
├── PRD.md                  Product requirements and acceptance checks
├── HLD.md                  System architecture and deployment
├── LLD.md                  Component contracts and state transitions
├── Start AeroClick.cmd     Windows launcher
├── dashboard.py            Desktop navigation, settings and gesture guide
├── gesture_guide.py        Translucent onboarding guide
├── live_hud.py             Live status and action overlay
├── laptop.py               Gesture panel and laptop actions
├── web/index.html          Browser demo, camera controls and canvas
├── showcase.py             Windows Studio interface and input modes
├── challenge.py            Target sequence, hold timing and scoring
├── main.py                 Gesture classifier, filters and desktop controller
├── test_dashboard.py       Launcher and Studio rendering checks
├── test_laptop.py          Shortcut, camera loop and canvas simulations
├── test_challenge.py       Timing and boundary tests
├── test_gestures.py        Gesture transition simulations
├── test_scroll.py          Manual Windows wheel diagnostic
├── requirements.txt        Python dependencies
└── .github/workflows/      Studio and browser checks
```

## Testing

Run these checks from the project folder after installing dependencies.

```powershell
.\venv\Scripts\python.exe -m unittest -v test_challenge test_dashboard test_laptop
.\venv\Scripts\python.exe test_gestures.py
```

- [Dashboard tests](test_dashboard.py) and [laptop tests](test_laptop.py) exercise the launcher, simulated camera input, shortcut selection and canvas editing. Verify physical tracking and display brightness separately on the target laptop.
- [Challenge tests](test_challenge.py) cover timing, interrupted holds, target boundaries and the final score.
- [Gesture tests](test_gestures.py) simulate classification, transitions, repeated poses and conflicting actions.
- [Studio workflow](.github/workflows/studio.yml) checks Python compilation, challenge behavior and rendering without a display.
- [Web workflow](.github/workflows/web.yml) compares the published HTML with the source and exercises both activities, mobile layout and simulated camera startup in Chrome.

[The scroll diagnostic](test_scroll.py) sends real Windows wheel events. Run it separately with a scrollable window open. Press **U** for up, **D** for down and **Q** to exit.

### Preview the web app locally

```powershell
py -3.12 -m http.server 8000 --bind 127.0.0.1 --directory web
```

Open [localhost:8000](http://localhost:8000). Camera mode needs an internet connection to fetch the tracking library and model. Press **Ctrl + C** in PowerShell to stop the server.

<details>
<summary><strong>Updating the public demo</strong></summary>

The live demo uses a fixed commit on rawcdn.githack.com. After editing [web/index.html](web/index.html), check the [web workflow](https://github.com/vedha-333/-AeroClick/actions/workflows/web.yml) and replace the demo URLs in this README with the verified URL for the new commit.

</details>

## Troubleshooting

| Symptom | What to try |
| --- | --- |
| The browser camera won’t start | Check camera permission and WebGL support. Allow the model to load, or use mouse or touch. |
| Windows opens the wrong camera | Select a different camera number in **Settings**, or pass `--camera 1` to `main.py` or `showcase.py`. |
| The target ring keeps resetting | Hold only your index finger up and keep the pointer inside the ring for the full 0.45 seconds. Losing tracking resets the hold. |
| Air ink skips strokes | Keep the thumb and index fingertip visible, curl the other fingers and face a light source. |
| The controller won’t scroll | Move the pointer outside the AeroClick window and over the page you want to scroll. |
| The pointer moves too far | Lower sensitivity with **−** in the controller window. |

## 🤝 Contributing

In your pull request, describe the behavior you changed and how you tested it. For tracking issues, include the input mode, the gesture you made and the action AeroClick recognized. For interface changes, a screenshot with the camera preview hidden is helpful.

## 📚 Technical references

- [MediaPipe](https://github.com/google-ai-edge/mediapipe) for hand landmark detection.
- [OpenCV](https://github.com/opencv/opencv) for camera capture and rendering on Windows.
- [One Euro filter](https://gery.casiez.net/1euro/) by Géry Casiez, Nicolas Roussel and Daniel Vogel for speed-adaptive smoothing.

---

<div align="center">

Created by **[Vedant Yadav Pandilwad](https://github.com/vedha-333)** · [MIT License](LICENSE)

[Back to top](#aeroclick)

</div>
