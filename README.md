<div align="center">

# AeroClick Studio

![AeroClick Studio — Point, hold, draw in midair](studio.svg)

**Use your hand to race through six targets, draw in midair, or control your Windows desktop.**

[**Launch the live demo ↗**](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html) · [Download Windows source](https://github.com/vedha-333/-AeroClick/archive/refs/heads/aeroclick-showcase.zip) · [View tests](https://github.com/vedha-333/-AeroClick/actions?query=branch%3Aaeroclick-showcase)

</div>

## Try it in a minute

Open the [browser demo](https://rawcdn.githack.com/vedha-333/-AeroClick/a1085593d814dfdb7a29cb9bbc52e2743c0a9173/web/index.html) and start with your mouse or touchscreen. If the preview host asks for confirmation, check that the path begins with `vedha-333/-AeroClick` and continue.

1. **Hit six targets.** In **Precision**, hover over the first ring or press and hold inside it for 0.45 seconds. The first hit starts the clock. Finish the other five to set a time.
2. **Switch to your hand.** Select **Enable camera**, allow webcam access, and raise your index finger. Watch the input label change to **Point**. Try to beat your time.
3. **Sign your name.** Select **Air ink**, choose a color, and pinch your thumb and index finger together to draw. Separate them to lift the pen. With a mouse or touchscreen, drag to draw.
4. **Finish the demo.** Select **Stop camera** to return to mouse or touch input.

The browser loads MediaPipe and its hand-tracking model when you enable the camera. Video processing runs locally in the tab. The demo sends no camera frames to a server.

## Choose a version

| Version | What you can do | What you need |
| --- | --- | --- |
| [Web Studio](web/index.html) | Play Precision and draw on the page | A browser with mouse or touch input. Camera mode also needs WebGL and webcam permission. |
| [Windows Studio](showcase.py) | Present both activities fullscreen with a live hand skeleton, gesture label and frame rate | Python and a webcam, or `--mouse` for rehearsal |
| [Windows controller](main.py) | Move the system pointer, click, scroll, drag and navigate back | Python and a webcam |

Both Studio versions keep gestures inside the demo. **Only the Windows controller sends input to other applications.**

## Run on Windows

Install [Python 3.12](https://www.python.org/downloads/windows/) and [Git for Windows](https://git-scm.com/download/win). Open PowerShell and run these commands once.

```powershell
Set-Location "$HOME\Downloads"
git clone --branch aeroclick-showcase https://github.com/vedha-333/-AeroClick.git AeroClick-Showcase
Set-Location AeroClick-Showcase
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If you downloaded the ZIP, extract it and open PowerShell in the folder containing `requirements.txt`. Start with the `py -3.12 -m venv venv` line.

### Launch Studio

Choose one command from the project folder.

```powershell
# Use the default webcam
.\venv\Scripts\python.exe showcase.py

# Rehearse with a mouse, without opening the camera
.\venv\Scripts\python.exe showcase.py --mouse

# Use a second camera
.\venv\Scripts\python.exe showcase.py --camera 1
```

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

### Control the Windows desktop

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

## How it works

**Tracking.** The Windows apps use OpenCV to mirror webcam frames and MediaPipe Hands to locate 21 landmarks on one hand. The gesture classifier compares fingertips with finger joints and scales the pinch threshold to palm size.

**Pointer movement.** The Windows apps smooth fingertip coordinates with One Euro filters. The desktop controller also adjusts cursor gain with movement speed so small corrections and longer sweeps feel different.

**Gesture transitions.** Raising three fingers can briefly look like a two-finger pose. The desktop controller combines recent frames, confirmation counts and action locks to reduce accidental clicks during those transitions.

**Browser implementation.** The web demo uses MediaPipe Hand Landmarker and draws to an HTML canvas. It recognizes pointing and pinching for the two activities. The Windows controller handles the full gesture set separately.

## Troubleshooting

| Symptom | What to try |
| --- | --- |
| The browser camera won’t start | Check camera permission and WebGL support. Allow the model to load, or use mouse or touch. |
| Windows opens the wrong camera | Try `showcase.py --camera 1`. The controller uses camera index `0` in `main.py`. |
| The target ring keeps resetting | Hold only your index finger up and keep the pointer inside the ring for the full 0.45 seconds. Losing tracking resets the hold. |
| Air ink skips strokes | Keep the thumb and index fingertip visible, curl the other fingers and face a light source. |
| The controller won’t scroll | Move the pointer outside the AeroClick window and over the page you want to scroll. |
| The pointer moves too far | Lower sensitivity with **−** in the controller window. |

## Development and tests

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

The public demo link points to a specific commit on rawcdn.githack.com. After changing [web/index.html](web/index.html), update the demo links in this README to the verified new commit.

---

Created by **Vedant Yadav Pandilwad** · [MIT License](LICENSE)
