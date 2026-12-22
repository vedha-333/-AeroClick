"""AeroClick desktop launcher. Only the selected activity opens the webcam."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / ".aeroclick.json"
BG, PANEL, HERO = "#0d1119", "#1a2030", "#142d31"
TEXT, SOFT, MINT, VIOLET, GOLD = "#f4f7ff", "#b4bfd2", "#73efc1", "#c6adff", "#ffcf80"
LEVELS = ("Low", "Medium", "High")
GUIDE = [
    ("Laptop controls", "Hold up only your little finger for 1.1 seconds, or press M. Point at a tile and hold until the bar fills. Move off before repeating. Select Back to mouse to return."),
    ("Move", "Raise your index finger only. Move its tip to steer the pointer."),
    ("Scroll", "Point and move vertically over the page, outside the camera window."),
    ("Left click", "Bring thumb and index tips together, then release. Curl the other fingers."),
    ("Right click", "Raise your index and middle fingers. Return to pointing after the click."),
    ("Double click", "Raise your index, middle and ring fingers together. Keep your little finger down."),
    ("Go back", "Raise four fingers with your thumb tucked. This sends Alt + Left."),
    ("Drag and drop", "Pinch, then close your fist within two seconds. Move your fist and open to release."),
    ("Pause", "Spread all five fingers, including the thumb. Keep your palm open to stay paused."),
]


def preferences(path=CONFIG):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        camera, level, mouse = data["camera"], data["level"], data["mouse"]
        if (type(camera) is int and 0 <= camera <= 99 and
                type(level) is int and level in range(3) and isinstance(mouse, bool)):
            return camera, level, mouse
    except (OSError, KeyError, ValueError, TypeError):
        pass
    return 0, 1, False


def command(mode, camera, level, mouse):
    args = ["--camera", str(camera)]
    if mode == "control":
        return [sys.executable, "main.py", *args, "--sensitivity", str(level)]
    if mode not in ("ink", "targets"):
        raise ValueError(mode)
    return [sys.executable, "showcase.py", *(["--mouse"] if mouse else args),
            *(["--ink"] if mode == "ink" else [])]


def label(parent, text, size=15, color=TEXT, bold=False, **kw):
    widget = tk.Label(parent, text=text, fg=color, bg=parent["bg"], anchor="w",
                      font=("Segoe UI", -size, "bold" if bold else "normal"), justify="left", **kw)
    widget.pack(fill="x", pady=3)
    return widget


def button(parent, title, action, color=PANEL, side="left"):
    b = tk.Button(parent, text=title, command=action, font=("Segoe UI", -14, "bold"),
                  bg=color, fg=TEXT if color == PANEL else BG, relief="flat", bd=0,
                  activebackground="#e4f8ff", activeforeground=BG, cursor="hand2",
                  padx=17, pady=10)
    b.pack(side=side, padx=(0, 8), pady=5)
    return b


def illustration(parent):
    c = tk.Canvas(parent, width=265, height=195, bg=HERO, highlightthickness=0)
    c.pack(side="right")
    for r in (34, 59, 82):
        c.create_oval(138-r, 91-r, 138+r, 91+r, outline="#346165", width=1)
    for i in range(36):
        a = math.radians(i * 10)
        x, y = 138 + 82 * math.cos(a), 91 + 82 * math.sin(a)
        c.create_oval(x-2, y-2, x+2, y+2, fill=MINT if i % 3 == 0 else "#447275", outline="")
    c.create_arc(79, 32, 197, 150, start=34, extent=108, style="arc", outline=MINT, width=4)
    c.create_line(8, 152, 51, 62, 70, 164, 108, 125, 137, 88, smooth=True, fill=VIOLET, width=3)
    c.create_polygon(131, 72, 146, 137, 159, 118, 181, 151, 195, 142, 173, 109, 198, 106,
                     fill=MINT, outline=HERO, width=3)


class Dashboard:
    def __init__(self, root):
        self.root = root
        self.camera, self.level, self.mouse = preferences()
        self.hold = 1
        try:
            value = json.loads(CONFIG.read_text(encoding="utf-8"))["hold"]
            if type(value) is int and value in range(3):
                self.hold = value
        except (OSError, KeyError, ValueError, TypeError):
            pass
        self.child = None
        root.title("AeroClick  /  Desktop")
        root.configure(bg=BG)
        root.geometry("960x710")
        root.minsize(840, 675)
        header = tk.Frame(root, bg=BG)
        header.pack(fill="x", padx=28, pady=(18, 10))
        button(header, "Settings", self.settings, side="right")
        button(header, "Gesture guide", self.guide, side="right")
        button(header, "Home", self.home, side="right")
        label(header, "AeroClick", 28, MINT, True)
        self.body = tk.Frame(root, bg=BG)
        self.body.pack(fill="both", expand=True, padx=28)
        self.footer = label(root, "", 14, SOFT)
        self.footer.pack_configure(padx=28, pady=(6, 17))
        self.home()

    def clear(self):
        for widget in self.body.winfo_children():
            widget.destroy()
        practice = "Mouse" if self.mouse else "Camera"
        self.footer.config(text=f"Camera {self.camera}     /     Sensitivity   {LEVELS[self.level]}     /     Studio input   {practice}")

    def home(self):
        self.clear()
        hero = tk.Frame(self.body, bg=HERO, padx=25, pady=17)
        hero.pack(fill="x", pady=(5, 10))
        illustration(hero)
        label(hero, "WINDOWS   /   GESTURE CONTROL", 13, MINT, True)
        label(hero, "Control your laptop", 34, TEXT, True)
        label(hero, "Point to move. Pinch to click. Open your palm to pause.", 15, TEXT, wraplength=440)
        label(hero, "Hold up only your little finger for 1.1 s for laptop shortcuts. Focus the preview and press Esc to exit.", 14, SOFT, wraplength=420)
        button(hero, "Start Virtual Mouse   →", lambda: self.launch("control"), MINT)
        label(self.body, "Studio   /   Practice inside the app", 17, TEXT, True)
        cards = tk.Frame(self.body, bg=BG)
        cards.pack(fill="both", expand=True, pady=7)
        cards.columnconfigure((0, 1), weight=1, uniform="tiles")
        cards.rowconfigure(0, weight=1)
        for col, (mode, name, desc, color) in enumerate([
            ("ink", "Air Canvas", "Drag to draw. Release to lift." if self.mouse else "Pinch to draw. Separate your fingers to lift the pen.", VIOLET),
            ("targets", "Precision Challenge", "Hold each ring for 0.45 seconds. Finish six to set a time.", GOLD)
        ]):
            tile = tk.Frame(cards, bg=PANEL, padx=22, pady=14)
            tile.grid(row=0, column=col, sticky="nsew", padx=(8, 0) if col else (0, 8))
            label(tile, name, 23, color, True)
            label(tile, desc, 15, SOFT, wraplength=322, height=2)
            label(tile, "E   Eraser      Z   Undo      S   Save" if not col else "R   Restart      F   Fullscreen", 13)
            button(tile, "Open canvas" if not col else "Start challenge",
                   lambda m=mode: self.launch(m), color).configure(width=17)

    def settings(self):
        self.clear()
        label(self.body, "Settings", 31, TEXT, True)
        box = tk.Frame(self.body, bg=PANEL, padx=24, pady=18)
        box.pack(fill="x", pady=10)
        label(box, "Camera number", 18, MINT, True)
        label(box, "Use 0 for the default webcam or try 1 for a second camera.", 15, SOFT)
        camera = tk.StringVar(value=str(self.camera))
        tk.Spinbox(box, from_=0, to=99, textvariable=camera, font=("Segoe UI", -18), width=6).pack(anchor="w", pady=6)
        level, mouse = tk.IntVar(value=self.level), tk.IntVar(value=int(self.mouse))
        hold = tk.IntVar(value=self.hold)
        for title, choices, var in [("Virtual Mouse sensitivity", LEVELS, level),
                                     ("Laptop shortcut hold time", ("0.6 seconds", "0.85 seconds", "1.2 seconds"), hold),
                                     ("Studio input", ("Webcam", "Mouse rehearsal"), mouse)]:
            label(box, title, 18, MINT, True)
            row = tk.Frame(box, bg=PANEL)
            row.pack(fill="x", pady=7)
            for i, name in enumerate(choices):
                tk.Radiobutton(row, text=name, variable=var, value=i, bg=PANEL, fg=TEXT,
                               selectcolor=BG, activebackground=PANEL, activeforeground=MINT,
                               font=("Segoe UI", -16), padx=10).pack(side="left")

        def save():
            value = camera.get().strip()
            if not value.isdecimal() or len(value) > 2:
                messagebox.showerror("Camera", "Enter a camera number from 0 to 99.")
                return
            data = dict(camera=int(value), level=level.get(), mouse=bool(mouse.get()), hold=hold.get())
            try:
                CONFIG.write_text(json.dumps(data), encoding="utf-8")
            except OSError as error:
                messagebox.showerror("Could not save preferences", str(error))
                return
            self.camera, self.level, self.mouse, self.hold = data.values()
            self.home()

        button(box, "Save settings", save, MINT)
        button(box, "Cancel", self.home)

    def guide(self):
        self.clear()
        label(self.body, "Gesture guide", 31, TEXT, True)
        label(self.body, "Select a Virtual Mouse action to see how to perform it.", 16, SOFT)
        panel = tk.Frame(self.body, bg=PANEL, padx=20, pady=15)
        panel.pack(fill="x", pady=14)
        actions = tk.Listbox(panel, width=19, height=len(GUIDE), font=("Segoe UI", -18), fg=TEXT, bg=BG,
                             selectbackground=MINT, selectforeground=BG, bd=0, exportselection=False)
        actions.pack(side="left", padx=(0, 25))
        for name, _ in GUIDE:
            actions.insert("end", name)
        heading = label(panel, "", 25, MINT, True)
        help_text = label(panel, "", 18, wraplength=445)

        def update(event=None):
            if actions.curselection():
                name, tip = GUIDE[actions.curselection()[0]]
                heading.config(text=name)
                help_text.config(text=tip)

        actions.bind("<<ListboxSelect>>", update)
        actions.selection_set(0)
        update()
        label(self.body, "Virtual Mouse   /   H replay guide     Space skip     + and - sensitivity", 15, SOFT)
        label(self.body, "Studio   /   1 targets     2 canvas     V preview     F fullscreen     Esc return", 15, SOFT)
        button(self.body, "Back to dashboard", self.home, MINT)

    def launch(self, mode):
        if self.child is not None:
            return
        args = command(mode, self.camera, self.level, self.mouse)
        if mode == "control":
            args.extend(["--hold", str((.6, .85, 1.2)[self.hold])])
        try:
            self.child = subprocess.Popen(args, cwd=ROOT)
        except OSError as error:
            messagebox.showerror("Launch failed", str(error))
            return
        self.root.withdraw()
        self.root.after(200, self.wait)

    def wait(self):
        code = self.child.poll()
        if code is None:
            self.root.after(200, self.wait)
            return
        self.child = None
        self.root.deiconify()
        self.root.lift()
        if code:
            messagebox.showerror("Activity stopped", "Check your camera number and close other webcam apps. "
                                 "For Studio, you can also select Mouse rehearsal in Settings. "
                                 "See the terminal for details.")


if __name__ == "__main__":
    window = tk.Tk()
    Dashboard(window)
    window.mainloop()
