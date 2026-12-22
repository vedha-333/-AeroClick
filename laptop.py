"""Hands-free Windows shortcut panel. Dwell only while pointing."""
import subprocess

TILES = ("Volume -", "Volume +", "Play / pause", "Dimmer", "Brighter",
         "Switch app", "Minimize", "Scroll", "Back to mouse")


def tile_at(point):
    if point is None:
        return None
    x, y = point
    for i in range(9):
        left, top = 62 + 174 * (i % 3), 90 + 100 * (i // 3)
        if left <= x < left + 164 and top <= y < top + 90:
            return i
    return None


class Panel:
    def __init__(self, hold=.85):
        self.hold = hold
        self.active = False
        self.scroll = True
        self.pinky_since = None
        self.hover = None
        self.progress = 0
        self.message = ""
        self.brightness = None

    def toggle(self):
        self.active = not self.active
        self.hover = None
        self.progress = 0
        self.message = ""
        self.pinky_since = None

    def update(self, pinky, point, now):
        if pinky:
            if self.pinky_since is None:
                self.pinky_since = now
            elif now - self.pinky_since >= 1.1:
                self.toggle()
                self.pinky_since = float("inf")
        else:
            self.pinky_since = None
        if not self.active:
            return
        target = tile_at(point)
        if target != self.hover:
            self.hover, self.entered, self.progress = target, now, 0
        if target is None or self.progress >= 1:
            return
        self.progress = min(1, (now - self.entered) / self.hold)
        if self.progress >= 1:
            return target

    def execute(self, target, keys):
        self.message = TILES[target]
        if target in (0, 1, 2):
            keys.press(("volumedown", "volumeup", "playpause")[target], presses=2 if target != 2 else 1)
        elif target in (3, 4):
            if self.brightness is not None:
                return
            delta = -10 if target == 3 else 10
            script = """
            $ErrorActionPreference = 'Stop'
            $m = Get-CimInstance -Namespace root/wmi -ClassName WmiMonitorBrightness |
                 Where-Object Active | Select-Object -First 1
            if (!$m) { exit 1 }
            $method = Get-CimInstance -Namespace root/wmi -ClassName WmiMonitorBrightnessMethods |
                      Where-Object { $_.InstanceName -eq $m.InstanceName }
            $v = [byte][Math]::Min(100, [Math]::Max(5, [int]$m.CurrentBrightness + (STEP)))
            $r = Invoke-CimMethod -InputObject $method -MethodName WmiSetBrightness -Arguments @{
                Timeout=[uint32]1
                Brightness=$v
            }
            exit $r.ReturnValue
            """.replace("STEP", str(delta))
            self.brightness = subprocess.Popen(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                creationflags=subprocess.CREATE_NO_WINDOW, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.message = "Adjusting brightness..."
        elif target == 5:
            keys.hotkey("alt", "tab")
        elif target == 6:
            window = keys.getActiveWindow()
            if window is None or window.title.startswith("AeroClick"):
                self.message = "Focus another app first"
            else:
                window.minimize()
        elif target == 7:
            self.scroll = not self.scroll
            self.message = "Scroll on" if self.scroll else "Scroll off"
        else:
            self.toggle()

    def draw(self, cv, frame, point):
        if self.brightness is not None and self.brightness.poll() is not None:
            self.message = "Brightness unavailable" if self.brightness.returncode else "Brightness adjusted"
            self.brightness = None
        canvas = cv.resize(frame, (640, 480))
        canvas[:] = (canvas * .30).astype("uint8")
        mint = (180, 245, 100)
        def text(value, x, y, size=.55, color=(245, 245, 245)):
            cv.putText(canvas, value, (x, y), cv.FONT_HERSHEY_SIMPLEX, size, color, 1, cv.LINE_AA)
        text("LAPTOP CONTROLS", 62, 43, .77, mint)
        text("Point and hold to select. Move off the tile to repeat.", 62, 70)
        for i, title in enumerate(TILES):
            x, y = 62 + 174 * (i % 3), 90 + 100 * (i // 3)
            if i == 7:
                title += " ON" if self.scroll else " OFF"
            cv.rectangle(canvas, (x, y), (x+163, y+89), (54, 40, 34), -1)
            width = cv.getTextSize(title, cv.FONT_HERSHEY_SIMPLEX, .55, 1)[0][0]
            text(title, x+(164-width)//2, y+50)
            if i == self.hover:
                cv.rectangle(canvas, (x, y), (x+163, y+89), mint, 2)
                cv.line(canvas, (x, y+85), (x+int(163*self.progress), y+85), mint, 5)
        text(self.message or "Mouse input suspended", 62, 424, .64, mint)
        text("Little finger only for 1.1 s or M to return", 62, 455)
        if point:
            cv.circle(canvas, point, 10, mint, 3, cv.LINE_AA)
        frame[:] = cv.resize(canvas, (frame.shape[1], frame.shape[0]))
