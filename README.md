<div align="center">

# AeroClick Studio

**Hand tracking for touchless mouse control, target practice and air drawing**

[![Try the demo](https://img.shields.io/badge/Live_demo-Play_now-C3FB67?style=for-the-badge&logo=googlechrome&logoColor=white)](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](requirements.txt)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Hands-775BD3?style=for-the-badge)](https://github.com/google-ai-edge/mediapipe)
[![License](https://img.shields.io/badge/License-MIT-30323C?style=for-the-badge)](LICENSE)

[![AeroClick Studio — Point, hold, draw in midair](studio.svg)](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html)

[**Open live demo**](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html) · [**Download Windows source**](https://github.com/vedha-333/-AeroClick/archive/refs/heads/aeroclick-showcase.zip) · [**View test runs**](https://github.com/vedha-333/-AeroClick/actions?query=branch%3Aaeroclick-showcase)

[Quick start](#quick-start) · [Gestures](#gestures) · [Architecture](#architecture) · [Project map](#project-map) · [Testing](#testing) · [Troubleshooting](#troubleshooting)

</div>

## 🎯 Overview

AeroClick turns a standard webcam into a mouse. Point to move the cursor, pinch to click, or close your hand after a pinch to drag an object. The Windows controller tracks one hand and translates its movements into system input.

**Studio** gives you a place to practice those movements. Race through six targets or draw your initials without clicking anything outside the canvas.

| Choose | Best for | Input |
| --- | --- | --- |
| [Web Studio](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html) | Sharing a demo that opens in a browser | Webcam, mouse or touch |
| [Windows Studio](showcase.py) | Presenting fullscreen with a live hand skeleton and frame rate | Webcam or mouse |
| [Desktop controller](main.py) | Controlling other Windows applications | Webcam |

## ⚡ Try it in 60 seconds

1. **Get a baseline.** Open the [live demo](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html). In **Precision**, hover over the first ring or press and hold for 0.45 seconds. The first hit starts the clock. The sixth stops it.
2. **Try the same course hands-free.** Select **Enable camera** and allow webcam access. Raise your index finger until the input label reads **Point**. Restart the round and compare your time with your session best.
3. **Write your initials.** Switch to **Air ink**, choose a color and pinch your thumb and index finger together. Separate them to lift the pen. With a mouse or touchscreen, drag to draw.

> [!TIP]
> The preview host may ask you to confirm the repository path before opening the demo. Look for `vedha-333/-AeroClick`.

**Camera privacy.** The browser loads MediaPipe and the hand model when you enable the camera. It processes frames in the tab without uploading video. Choose **Stop camera** to release the webcam. Mouse and touch work without camera access.

<a id="quick-start"></a>
## 🚀 Quick start on Windows

Install [Python 3.12](https://www.python.org/downloads/windows/) and [Git for Windows](https://git-scm.com/download/win). Run these commands in PowerShell to create a local copy in Downloads.

```powershell
Set-Location "$HOME\Downloads"
git clone --branch aeroclick-showcase https://github.com/vedha-333/-AeroClick.git AeroClick-Showcase
Set-Location AeroClick-Showcase
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If you downloaded the ZIP, extract it and open PowerShell in the folder containing `requirements.txt`. Start with the `py -3.12 -m venv venv` line.

### Start Windows Studio

```powershell
.\venv\Scripts\python.exe showcase.py
```

Add `--mouse` to rehearse without opening the webcam, or `--camera 1` to use a second camera.

<details>
<summary><strong>Windows Studio keyboard shortcuts</strong></summary>

| Key | Windows Studio action |
| --- | --- |
| **1** | Start a fresh Precision round |
| **2** | Switch to Air ink |
| **C** | Cycle ink colors |
| **R** | Restart the challenge or clear the canvas |
| **F** | Toggle fullscreen |
| **V** | Hide or show the camera preview. Tracking continues while hidden. |
| **Q** or **Esc** | Exit Studio and release the camera |

The best time lasts for the current session. Save a screenshot before closing if you want to keep a drawing.

</details>

<a id="gestures"></a>
## 🖐️ Desktop gestures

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

Press **Space** to dismiss the tutorial. Use **+** and **−** to adjust sensitivity while the controller window has focus. Return to a pointing pose between clicks so the controller can recognize the next action.

<a id="architecture"></a>
## 🧠 How AeroClick works

```mermaid
flowchart TD
    A[Webcam] --> B[MediaPipe hand landmarks]
    B --> C[Windows gesture classifier]
    C --> D[One Euro smoothing]
    D --> E[Windows Studio canvas]
    D --> F[Desktop cursor movement]
    C --> G[Gesture history and action locks]
    G --> H[Desktop clicks, scrolling and dragging]
    B --> I[Browser point and pinch detection]
    I --> J[Web Studio canvas]
    K[Mouse or touch] --> J
```

### What keeps a gesture from triggering the wrong action?

Raising three fingers for a double-click can briefly look like a two-finger right-click. The Windows controller keeps an eight-frame history, gives recent observations more weight and waits for confirmation before firing an action. A short lock helps prevent another click as the hand relaxes.

| Component | Role in AeroClick |
| --- | --- |
| OpenCV and NumPy | Capture and mirror Windows camera frames, map coordinates and draw the feedback overlay. |
| MediaPipe Hands | Locate 21 hand landmarks. The Windows classifier compares fingertip distances with palm size to recognize a pinch at different distances from the camera. |
| One Euro filter | Reduce fingertip jitter during slow movements while responding to faster sweeps. The desktop controller also adjusts cursor gain with movement speed. |
| PyAutoGUI | Send pointer movements, clicks, wheel events and keyboard shortcuts to Windows. |
| JavaScript and Canvas | Run the browser challenge and drawing tools with MediaPipe Hand Landmarker or pointer input. |

<a id="project-map"></a>
## 📁 Project map

```text
AeroClick-Showcase/
├── web/index.html          Browser demo, camera controls and canvas
├── showcase.py             Windows Studio interface and input modes
├── challenge.py            Target sequence, hold timing and scoring
├── main.py                 Gesture classifier, filters and desktop controller
├── test_challenge.py       Timing and boundary tests
├── test_gestures.py        Gesture transition simulations
├── test_scroll.py          Manual Windows wheel diagnostic
├── requirements.txt        Python dependencies
└── .github/workflows/      Studio and browser checks
```

<a id="testing"></a>
## 🧪 Testing and development

Run these checks from the project folder after installing dependencies.

```powershell
.\venv\Scripts\python.exe -m unittest -v test_challenge
.\venv\Scripts\python.exe test_gestures.py
```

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

<a id="troubleshooting"></a>
## 🔧 Troubleshooting

| Symptom | What to try |
| --- | --- |
| The browser camera won’t start | Check camera permission and WebGL support. Allow the model to load, or use mouse or touch. |
| Windows opens the wrong camera | Try `showcase.py --camera 1`. The controller uses camera index `0` in `main.py`. |
| The target ring keeps resetting | Hold only your index finger up and keep the pointer inside the ring for the full 0.45 seconds. Losing tracking resets the hold. |
| Air ink skips strokes | Keep the thumb and index fingertip visible, curl the other fingers and face a light source. |
| The controller won’t scroll | Move the pointer outside the AeroClick window and over the page you want to scroll. |
| The pointer moves too far | Lower sensitivity with **−** in the controller window. |

## 🤝 Contributing

Start from `aeroclick-showcase` for Studio changes. In your pull request, describe the behavior you changed and how you tested it. For tracking issues, include the input mode, the gesture you made and the action AeroClick recognized. For interface changes, a screenshot with the camera preview hidden is helpful.

## 📚 Technical references

- [MediaPipe](https://github.com/google-ai-edge/mediapipe) for hand landmark detection.
- [OpenCV](https://github.com/opencv/opencv) for camera capture and rendering on Windows.
- [One Euro filter](https://gery.casiez.net/1euro/) by Géry Casiez, Nicolas Roussel and Daniel Vogel for speed-adaptive smoothing.

---

<div align="center">

Created by **[Vedant Yadav Pandilwad](https://github.com/vedha-333)** · [MIT License](LICENSE)

[Back to top](#aeroclick-studio)

</div>
