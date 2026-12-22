# AeroClick · High-Level Design (HLD)

[Overview](README.md) · [Product requirements](PRD.md) · [Low-level design](LLD.md)

**Central design decision.** A Windows process owns desktop input. A user can move the system pointer, click a target in another application and adjust supported laptop controls from the same camera session. Studio provides a separate place to practice with input confined to a canvas.

## System boundaries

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

The camera and vision nodes represent shared Python code. Each activity opens its own camera session. There is no separate tracking server or continuously running camera service.

| Boundary | Receives | Produces |
| --- | --- | --- |
| [Dashboard](dashboard.py) | Activity selection and saved settings | One child process with explicit launch arguments |
| [Virtual Mouse](main.py) | Webcam frames and keyboard commands | Windows input events, live preview and action feedback |
| [Laptop controls](laptop.py) | Little-finger hold, pointing coordinates and elapsed time | A single shortcut per completed tile hold |
| [Windows Studio](showcase.py) | Camera landmarks or mouse events | Canvas strokes, target scores and optional PNG exports |
| [Browser client](web/index.html) | Pointer events or optional in-tab tracking | Changes to its own HTML canvas |

## Windows activity lifecycle

```mermaid
sequenceDiagram
    actor User
    participant D as Desktop dashboard
    participant A as Selected Python activity
    participant C as Camera
    User->>D: Choose activity and input
    D->>A: Start child with settings
    D->>D: Hide dashboard and poll child
    opt Camera input selected
        A->>C: Open selected device
        C-->>A: Frames or device error
    end
    alt Activity runs
        A-->>User: Preview and feedback
        User->>A: Quit or close window
    else Startup fails
        A-->>D: Nonzero exit code
    end
    opt Camera was opened
        A->>C: Release device
    end
    D->>D: Observe exit and restore dashboard
    D-->>User: Show home or error message
```

The dashboard launches only one child at a time. This prevents competing camera sessions through the launcher. Another program or a second manually started instance can still occupy the camera. Mouse rehearsal bypasses capture entirely.

## Data flow and ownership

| Data | Lifetime and location | Reader or writer |
| --- | --- | --- |
| Camera frames and 21 hand landmarks | Local processing memory during tracking | OpenCV and MediaPipe on Windows, or MediaPipe in the browser |
| Gesture votes, pointer filters and drag state | Controller session | [Controller loop](main.py) |
| Camera number, sensitivity, input mode and shortcut hold time | Local `.aeroclick.json` beside the launcher | Dashboard settings |
| Challenge results and up to 15 canvas undo snapshots | Studio process memory | [Challenge](challenge.py) and Studio |
| Saved artwork | `drawings/*.png` until the user removes it | Explicit **S** command in Air Canvas |

AeroClick has no application database, login or video upload endpoint. The browser downloads tracking assets when camera mode is enabled. The Windows app depends on local Python packages. The project ignores preferences and exported drawings in Git.

## Design decisions and trade-offs

- **One activity per child process.** A camera failure can end the child and return the user to the launcher. Starting a fresh activity also resets scores and other in-memory state.
- **Local gesture recognition.** Pointer control does not depend on a network round trip. Camera quality, lighting and frame rate affect recognition. Frame-count thresholds take longer on slower hardware.
- **Separate command panel.** While the panel is active, pointing selects a tile without moving the desktop pointer. Waiting for the selection bar reduces accidental commands but adds a short delay.
- **Desktop effects are explicit.** Studio draws only inside its window. Virtual Mouse can affect whichever app has focus, even when the gesture guide is visible. The guide is an overlay, not a pause control.

## Failure handling

| Condition | Current response | Recovery |
| --- | --- | --- |
| Camera unavailable or disconnected | The activity reports failure. The launcher restores its window. | Close other camera apps, change the camera index or rehearse with a mouse. |
| No hand in a valid frame | Motion filters and pose history reset. Drag release uses the controller's release counter. | Bring the hand back into view and point. |
| Brightness interface unavailable | The shortcut panel reports that brightness is unavailable. | Use the laptop's own brightness controls. |
| Drawing cannot be saved | Studio displays a save error. | Check folder permissions and retry before exiting. |
| Browser model download or camera permission fails | The page returns to pointer input. | Continue with mouse or touch. |

## Deployment and verification

The [Windows setup](README.md#windows-setup) runs from source using Python 3.12. [Start AeroClick.cmd](Start%20AeroClick.cmd) starts the dashboard from the project's virtual environment. A packaged Windows installer is a [future distribution option](PRD.md#future-work).

The current [Vercel configuration](vercel.json) publishes only the static `web/` directory. [Deployment exclusions](.vercelignore) keep Windows source files out of framework detection. A browser session has no bridge to the desktop controller.

For changes to the control path, run the [automated checks](README.md#testing) and complete the [physical-device acceptance checks](PRD.md#manual-acceptance). Simulated input alone cannot establish real camera accuracy or monitor compatibility.
