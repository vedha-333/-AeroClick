# AeroClick · Product Requirements Document (PRD)

[Overview](README.md) · [High-level design](HLD.md) · [Low-level design](LLD.md)

**Product goal.** Let a Windows user operate the pointer and common laptop controls with one hand in view of a webcam. Someone trying AeroClick for the first time should also have a place to practice gestures without interacting with other applications.

This document describes the current source distribution. The acceptance criteria define what to check. They do not certify performance on every laptop.

## Users and tasks

| User | Task | Successful outcome |
| --- | --- | --- |
| Laptop user | Navigate a document while away from the mouse | Move, scroll, click and pause without touching the document window |
| Presenter | Switch applications or pause playback | Trigger one intended command, then return to pointing |
| First-time user | Learn the gestures | See the recognized pose and practice target holds before controlling Windows |
| Creator | Sketch an idea | Draw separate strokes, undo a mistake and save the artwork |

## User journey

```mermaid
flowchart TD
    Start["Open AeroClick"] --> Setup["Choose camera and sensitivity"]
    Setup --> Decision{"What do you want to do?"}
    Decision -->|Control Windows| Mouse["Virtual Mouse"]
    Decision -->|Practice| Practice["Precision Challenge"]
    Decision -->|Draw| Canvas["Air Canvas"]
    Mouse -->|Little finger or M| Panel["Laptop controls"]
    Panel -->|Back to mouse| Mouse
    Mouse -->|Open palm| Pause["Pause pointer control"]
    Pause -->|Point| Mouse
    Practice --> Result["Review time and hold accuracy"]
    Canvas --> PNG["Save a PNG"]
    Mouse -->|Esc or Q| Home["Return to dashboard"]
    Result --> Home
    PNG --> Home
```

The browser experience is separate. It supports target practice and drawing inside the page. The desktop controller remains the primary product. A browser session does not control other applications.

## Functional requirements

**Core** items cover desktop operation and recovery. **Supporting** items cover practice, presentation and drawing. Each row specifies an observable acceptance check.

| ID | Priority | Requirement | Acceptance criterion |
| --- | --- | --- | --- |
| AC-01 | Core | Start and exit an activity | Launch Virtual Mouse from the dashboard. A second launch is blocked. With the preview focused, **Esc** or **Q** returns to the dashboard. |
| AC-02 | Core | Move and pause | Point at two separated desktop targets. The cursor follows the index fingertip. A recognized open palm pauses movement until the user resumes. |
| AC-03 | Core | Distinguish clicks | A pinch produces one left click. Two fingers produce a right click. Three produce a double click. Holding the pose does not repeat the action. |
| AC-04 | Core | Drag and release | Pinch an item and close the fist within two seconds. Moving the fist drags the item. Opening the hand releases it. A fist alone cannot start a drag. |
| AC-05 | Core | Navigate documents | Vertical pointing motion scrolls when enabled. Four fingers with the thumb tucked trigger one back command. Turning scroll off still permits movement. |
| AC-06 | Core | Select laptop commands | Hold only the little finger up for 1.1 seconds. Pointing at a tile fills its selection bar while the desktop cursor stays still. The command fires once per completed hold. |
| AC-07 | Core | Adjust preferences | Save a camera number, sensitivity, Studio input and shortcut hold time. Reopen the dashboard and confirm all four values persist. |
| AC-08 | Core | Understand tracking | The preview prompts for a hand when none is visible. **H** replays the guide and **Space** dismisses it. The guide identifies the recognized gesture. |
| AC-09 | Supporting | Measure precision | Complete six 0.45-second holds. Timing starts at the first hit and stops at the sixth. Two interrupted attempts and six hits yield 75% hold accuracy. |
| AC-10 | Supporting | Create and save artwork | Draw two separate strokes, erase a section, undo the erasure and save. The resulting PNG contains the canvas without the webcam preview. |
| AC-11 | Supporting | Practice without camera access | With mouse rehearsal selected, launch both Studio activities without opening the webcam. The browser also accepts pointer input before camera permission is granted. |

### Laptop command coverage

The panel provides volume adjustment, play or pause, brightness adjustment on supported displays, app switching, minimize, scroll toggle and return to mouse control. A user must be able to leave the panel even when a device-specific action fails.

## Quality and constraints

| Area | Expected behavior | Verification |
| --- | --- | --- |
| Recovery | A failed camera launch returns the user to the dashboard. Exiting a drag attempts to release the mouse button. | Test an unavailable camera and an interrupted drag. |
| Privacy | Camera frames stay in local processing memory. Only an explicit save exports artwork. | Inspect local outputs and confirm saved artwork excludes the camera image. |
| Feedback | Distinguish tracking loss, a recognized pose and a dispatched action. Keep the center of the normal preview clear. | Observe the preview with no hand, while pointing and immediately after a click. |
| Compatibility | The documented desktop target is Windows with Python 3.12 and the listed packages. Monitor brightness support varies. | Run setup on a clean machine and check supported and unsupported controls. |
| Performance | The interface displays frame rate. Track recognition delays and accidental actions on representative devices before setting release targets. | Record camera, lighting, observed frame rate and command results for each manual session. |

**Operational caution.** Virtual Mouse sends input to the active desktop. The gesture guide does not suspend that input. PyAutoGUI's corner fail-safe is disabled. Keep a keyboard available, use a disposable test document and focus the controller preview before pressing **Esc**.

## Manual acceptance

1. **Start with rehearsal.** Run Precision and Air Canvas with mouse input. Complete a round and inspect a saved PNG.
2. **Check tracking.** Start Virtual Mouse with the selected camera. Point, pause, resume and try each click gesture on a harmless test target. Count duplicate or unintended actions.
3. **Check release.** Drag a disposable item. Repeat while moving the hand out of view. Confirm the mouse button is released and a fist alone does not restart the drag.
4. **Check system commands.** Open the laptop panel, change volume once and keep pointing at the same tile. Verify it does not repeat. Restore the original setting. Confirm the panel remains usable if brightness control is unavailable.
5. **Check recovery.** Exit, reopen the controller and verify the camera can be acquired again. Try an unavailable camera index and restore the original preference afterward.

Use the [automated test suite](README.md#testing) alongside these checks. Record the Windows version, camera model, pass or fail result and observed errors. Automated tests use simulated input and cannot establish hardware compatibility.

## Future work

- Package the Windows app so users can install and launch it without setting up Python.
- Evaluate replacing the browser practice page with a desktop download page once a tested release is available.
- Measure click recognition and false activations across lighting conditions before publishing accuracy or latency claims.

These are proposed changes. No installer or downloadable executable is included in this source release.
