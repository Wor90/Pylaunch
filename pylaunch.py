#!/usr/bin/env python3
"""
PyLaunch v2.0 - Python File Runner for Kali Linux
- Opens script in a NEW terminal window
- Venv toggle: auto-activates venv before running
"""

import sys
import os
import subprocess
import tkinter as tk
from tkinter import filedialog, scrolledtext
import json
import shutil

# ─── Color Palette ───────────────────────────────────────────────────────────
BG        = "#0a0a0a"
BG2       = "#111111"
BG3       = "#1a1a1a"
BG4       = "#0e0e0e"
RED       = "#e60000"
RED_DIM   = "#8b0000"
RED_GLOW  = "#ff1a1a"
BORDER    = "#2a0000"
TEXT      = "#e8e8e8"
TEXT_DIM  = "#666666"
GREEN     = "#00ff41"
YELLOW    = "#ffc300"
CYAN      = "#00d4ff"

FONT_MONO = ("Courier New", 10)
FONT_UI   = ("Courier New", 11, "bold")
FONT_SM   = ("Courier New", 9)
FONT_XS   = ("Courier New", 8)

# ─── Config ───────────────────────────────────────────────────────────────────
CONFIG_PATH = os.path.expanduser("~/.config/pylaunch/config.json")

def load_config():
    try:
        with open(CONFIG_PATH) as f:
            return json.load(f)
    except Exception:
        return {}

def save_config(data):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(data, f, indent=2)

# ─── Terminal detection ───────────────────────────────────────────────────────
def find_terminal():
    for t in ["qterminal", "xterm", "gnome-terminal", "xfce4-terminal",
              "konsole", "lxterminal", "mate-terminal", "alacritty",
              "kitty", "terminator", "tilix"]:
        if shutil.which(t):
            return t
    return None

def build_terminal_cmd(terminal, shell_cmd, title="PyLaunch"):
    """
    Build launch command for each terminal.
    shell_cmd already ends with 'read _' to keep window open —
    but gnome-terminal needs --wait and bash -c "...; exec bash" pattern.
    """
    t = terminal
    # Wrap so terminal stays open even if script crashes early
    hold_cmd = f"bash -c {shell_cmd!r}"

    if t == "gnome-terminal":
        # gnome-terminal: use -- bash -c "..."; needs exec bash at end to hold
        hold = shell_cmd + "; exec bash"
        return [t, f"--title={title}", "--wait", "--", "bash", "-c", hold]
    elif t == "qterminal":
        return [t, "-e", hold_cmd]
    elif t == "xterm":
        return [t, "-T", title, "-fa", "Monospace", "-fs", "11", "-e", hold_cmd]
    elif t == "xfce4-terminal":
        return [t, f"--title={title}", "--hold", "-e", hold_cmd]
    elif t == "konsole":
        return [t, "--title", title, "--noclose", "-e", hold_cmd]
    elif t == "lxterminal":
        return [t, f"--title={title}", "-e", hold_cmd]
    elif t == "mate-terminal":
        return [t, f"--title={title}", "-e", hold_cmd]
    elif t == "alacritty":
        return [t, "-T", title, "-e", "bash", "-c", shell_cmd]
    elif t == "kitty":
        return [t, "--title", title, "bash", "-c", shell_cmd]
    elif t == "terminator":
        return [t, "-T", title, "-e", hold_cmd]
    elif t == "tilix":
        return [t, f"--title={title}", "-e", hold_cmd]
    else:
        return [t, "-e", hold_cmd]


# ─── Custom Toggle Switch ─────────────────────────────────────────────────────
class ToggleSwitch(tk.Canvas):
    def __init__(self, parent, variable, command=None, **kwargs):
        super().__init__(parent, width=50, height=26,
                         bg=BG4, highlightthickness=0, **kwargs)
        self.var = variable
        self.command = command
        self._draw()
        self.bind("<Button-1>", self._toggle)
        self.config(cursor="hand2")

    def _draw(self):
        self.delete("all")
        on = self.var.get()
        # Track
        track_col = RED_DIM if on else "#222222"
        self._rounded_rect(2, 5, 48, 21, 8, fill=track_col, outline="")
        # Knob
        kx = 37 if on else 13
        self.create_oval(kx-9, 4, kx+9, 22,
                         fill=RED_GLOW if on else "#444444", outline="")

    def _rounded_rect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
               x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
               x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        self.create_polygon(pts, smooth=True, **kw)

    def _toggle(self, _=None):
        self.var.set(not self.var.get())
        self._draw()
        if self.command:
            self.command()


# ─── Main App ─────────────────────────────────────────────────────────────────
class PyLaunchApp:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.file_path = None
        self.terminal = find_terminal()
        cfg = load_config()

        self.venv_enabled = tk.BooleanVar(value=cfg.get("venv_enabled", False))
        self.venv_path    = tk.StringVar(value=cfg.get("venv_path", ""))
        self.args_var     = tk.StringVar()

        self._setup_window()
        self._build_ui()
        self._boot_log()

        if initial_file:
            self.root.after(700,  lambda: self._load_file(initial_file))
            self.root.after(1100, self._run_file)

    # ── Window setup ──────────────────────────────────────────────────────────
    def _setup_window(self):
        self.root.title("PyLaunch")
        self.root.geometry("880x560")
        self.root.minsize(680, 440)
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.update_idletasks()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"880x560+{(sw-880)//2}+{(sh-560)//2}")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── UI Build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_topbar()
        self._div()
        self._build_filebar()
        self._div()
        self._build_venvbar()
        self._div()
        self._build_ctrlbar()
        self._div()
        self._build_log()
        self._div()
        self._build_statusbar()

    def _div(self):
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill=tk.X)

    def _build_topbar(self):
        bar = tk.Frame(self.root, bg=BG2, height=50)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)
        tk.Frame(bar, bg=RED, width=4).pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(bar, text="", font=("Courier New", 20, "bold"),
                 bg=BG2, fg=RED).pack(side=tk.LEFT, padx=(10,3))
        tk.Label(bar, text="PyLaunch", font=("Courier New", 15, "bold"),
                 bg=BG2, fg=RED_GLOW).pack(side=tk.LEFT)
        tk.Label(bar, text=" ",
                 font=("Courier New", 9), bg=BG2, fg=TEXT_DIM).pack(side=tk.LEFT)

        # terminal badge
        tname = self.terminal or "NO TERMINAL FOUND"
        tcol  = GREEN if self.terminal else "#ff4444"
        tk.Label(bar, text=f" {tname} ", font=FONT_XS,
                 bg="#140000", fg=tcol, padx=6, pady=3).pack(
            side=tk.RIGHT, padx=10, pady=14)
        tk.Label(bar, text="TERM:", font=FONT_XS,
                 bg=BG2, fg=TEXT_DIM).pack(side=tk.RIGHT)

    def _build_filebar(self):
        bar = tk.Frame(self.root, bg=BG3, height=40)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)
        tk.Frame(bar, bg=RED, width=3).pack(side=tk.LEFT, fill=tk.Y)
        self.path_var = tk.StringVar(value="  No file selected — click BROWSE")
        tk.Entry(bar, textvariable=self.path_var, bg=BG3, fg=TEXT_DIM,
                 relief=tk.FLAT, font=FONT_MONO, state="readonly",
                 readonlybackground=BG3).pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=7)
        self._btn(bar, "[ BROWSE ]", self._browse_file,
                  fg=RED_GLOW).pack(side=tk.RIGHT, padx=8, pady=7)

    def _build_venvbar(self):
        bar = tk.Frame(self.root, bg=BG4, height=38)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)
        tk.Frame(bar, bg="#1f1f1f", width=3).pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(bar, text="  VENV", font=("Courier New", 9, "bold"),
                 bg=BG4, fg=TEXT_DIM).pack(side=tk.LEFT, padx=(8,5))

        self.toggle = ToggleSwitch(bar, self.venv_enabled, command=self._on_venv_toggle)
        self.toggle.pack(side=tk.LEFT, pady=6)

        self.venv_state_lbl = tk.Label(bar, text="", font=FONT_XS, bg=BG4, fg=TEXT_DIM)
        self.venv_state_lbl.pack(side=tk.LEFT, padx=5)

        # Path row (shown only when ON)
        self.venv_row = tk.Frame(bar, bg=BG4)
        tk.Entry(self.venv_row, textvariable=self.venv_path,
                 bg="#0c0c0c", fg=CYAN, insertbackground=CYAN,
                 relief=tk.FLAT, font=FONT_MONO, width=34,
                 highlightthickness=1,
                 highlightbackground=BORDER,
                 highlightcolor=RED).pack(side=tk.LEFT, padx=(0,4), ipady=3)
        self._btn(self.venv_row, "[BROWSE]", self._browse_venv,
                  fg=CYAN, font=FONT_XS).pack(side=tk.LEFT)

        # Auto-detect on far right
        self._btn(bar, "[AUTO-DETECT]", self._auto_detect_venv,
                  fg=YELLOW, font=FONT_XS).pack(side=tk.RIGHT, padx=10)

        self._refresh_venv_ui()

    def _build_ctrlbar(self):
        bar = tk.Frame(self.root, bg=BG2, height=46)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        self._btn(bar, "▶  RUN IN TERMINAL", self._run_file,
                  bg=RED_DIM, fg="#ffffff", hover_bg=RED,
                  padx=16, pady=8,
                  font=("Courier New", 11, "bold")).pack(
            side=tk.LEFT, padx=12, pady=5)

        tk.Label(bar, text="ARGS:", font=FONT_SM,
                 bg=BG2, fg=TEXT_DIM).pack(side=tk.LEFT, padx=(10, 4))
        tk.Entry(bar, textvariable=self.args_var,
                 bg=BG3, fg=TEXT, insertbackground=RED,
                 relief=tk.FLAT, font=FONT_MONO, width=22,
                 highlightthickness=1,
                 highlightbackground=BORDER,
                 highlightcolor=RED).pack(side=tk.LEFT, pady=5)

        try:
            pv = sys.version.split()[0]
        except Exception:
            pv = "3.x"
        tk.Label(bar, text=f"python {pv}", font=FONT_SM,
                 bg=BG2, fg=RED_DIM).pack(side=tk.RIGHT, padx=14)

    def _build_log(self):
        hdr = tk.Frame(self.root, bg=BG2, height=22)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text="  LAUNCH LOG", font=("Courier New", 8, "bold"),
                 bg=BG2, fg=RED_DIM).pack(side=tk.LEFT, pady=2)
        self._btn(hdr, "CLEAR", self._clear_log,
                  fg=TEXT_DIM, font=FONT_XS).pack(side=tk.RIGHT, padx=8)
        self._div()

        self.log = scrolledtext.ScrolledText(
            self.root, bg=BG, fg=GREEN, font=FONT_MONO,
            relief=tk.FLAT, bd=0, wrap=tk.WORD,
            state=tk.DISABLED,
            selectbackground=RED_DIM, selectforeground="#fff",
            padx=10, pady=6, cursor="xterm",
            insertbackground=GREEN
        )
        self.log.pack(fill=tk.BOTH, expand=True)
        self.log.tag_config("error",   foreground="#ff4444")
        self.log.tag_config("warn",    foreground=YELLOW)
        self.log.tag_config("info",    foreground=TEXT_DIM)
        self.log.tag_config("success", foreground=GREEN)
        self.log.tag_config("cmd",     foreground=RED_GLOW)
        self.log.tag_config("cyan",    foreground=CYAN)
        self.log.tag_config("header",  foreground=RED,
                            font=("Courier New", 9, "bold"))

    def _build_statusbar(self):
        bar = tk.Frame(self.root, bg=BG2, height=20)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)
        self.status_lbl = tk.Label(bar, text="  Ready.",
                                   font=FONT_XS, bg=BG2, fg=TEXT_DIM, anchor="w")
        self.status_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(bar, text="PyLaunch v2.0  ",
                 font=FONT_XS, bg=BG2, fg=BORDER).pack(side=tk.RIGHT)

    # ── Button factory ────────────────────────────────────────────────────────
    def _btn(self, parent, text, cmd, bg=BG3, fg=TEXT,
             hover_bg="#222", hover_fg=None, padx=10, pady=4, font=FONT_UI):
        hover_fg = hover_fg or RED_GLOW
        b = tk.Label(parent, text=text, bg=bg, fg=fg, font=font,
                     padx=padx, pady=pady, cursor="hand2", relief=tk.FLAT)
        b.bind("<Enter>", lambda e: b.configure(bg=hover_bg, fg=hover_fg))
        b.bind("<Leave>", lambda e: b.configure(bg=bg, fg=fg))
        b.bind("<Button-1>", lambda e: cmd())
        return b

    # ── Boot log ──────────────────────────────────────────────────────────────
    def _boot_log(self):
        lines = [
            #("[ PyLaunch v2.0 ]  ☠  Kali Python Runner\n", "header"),
            ("─" * 50 + "\n", "info"),
            (f"  Python    : {sys.version.split()[0]}\n", "info"),
            (f"  Terminal  : {self.terminal or 'NOT FOUND — install qterminal or xterm'}\n",
             "info" if self.terminal else "error"),
            (f"  Platform  : {sys.platform}\n", "info"),
            ("─" * 50 + "\n", "info"),
            ("  Scripts run in a NEW terminal window.\n", "success"),
            ("  Toggle VENV ON → auto-activates venv before run.\n", "cyan"),
            ("  Right-click .py → Open With → PyLaunch = instant run.\n\n", "success"),
        ]
        def w(i=0):
            if i < len(lines):
                self._log(*lines[i])
                self.root.after(55, lambda: w(i+1))
        w()

    # ── File handling ─────────────────────────────────────────────────────────
    def _browse_file(self):
        p = filedialog.askopenfilename(
            title="Select Python File",
            filetypes=[("Python Files", "*.py"), ("All Files", "*.*")])
        if p:
            self._load_file(p)

    def _load_file(self, path):
        if not os.path.isfile(path):
            self._log(f"[ERROR] Not found: {path}\n", "error")
            return
        self.file_path = os.path.abspath(path)
        self.path_var.set(f"  {self.file_path}")
        self._log(f"\n[LOADED] {self.file_path}\n", "cmd")
        self.status_lbl.configure(text=f"  {os.path.basename(path)} loaded")
        if not self.venv_path.get():
            self._auto_detect_venv(silent=True)

    # ── Venv handling ─────────────────────────────────────────────────────────
    def _browse_venv(self):
        d = filedialog.askdirectory(title="Select venv folder")
        if d:
            if os.path.isfile(os.path.join(d, "bin", "activate")):
                self.venv_path.set(d)
                self._log(f"[VENV] Set → {d}\n", "cyan")
                self._save()
            else:
                self._log(f"[WARN] No bin/activate in: {d}\n", "warn")

    def _auto_detect_venv(self, silent=False):
        bases = []
        if self.file_path:
            d = os.path.dirname(self.file_path)
            bases = [d, os.path.dirname(d)]
        else:
            bases = [os.path.expanduser("~")]

        for base in bases:
            for name in ["venv", ".venv", "env", ".env", "virtualenv"]:
                candidate = os.path.join(base, name)
                if os.path.isfile(os.path.join(candidate, "bin", "activate")):
                    self.venv_path.set(candidate)
                    if not silent:
                        self._log(f"[VENV] Auto-detected → {candidate}\n", "cyan")
                    self._save()
                    return
        if not silent:
            self._log("[VENV] Nothing found nearby. Browse manually.\n", "warn")

    def _on_venv_toggle(self):
        self._refresh_venv_ui()
        self._save()
        label = "ON ✔" if self.venv_enabled.get() else "OFF"
        color = "cyan" if self.venv_enabled.get() else "info"
        self._log(f"[VENV] Toggled {label}\n", color)

    def _refresh_venv_ui(self):
        on = self.venv_enabled.get()
        if on:
            self.venv_row.pack(side=tk.LEFT, padx=6)
            self.venv_state_lbl.configure(text="ON", fg=RED_GLOW)
        else:
            self.venv_row.pack_forget()
            self.venv_state_lbl.configure(text="OFF", fg=TEXT_DIM)

    # ── Run ───────────────────────────────────────────────────────────────────
    def _run_file(self):
        if not self.file_path:
            self._log("[ERROR] No file selected. Use BROWSE.\n", "error")
            return
        if not self.terminal:
            self._log("[ERROR] No terminal found! Install qterminal or xterm.\n", "error")
            return

        script_dir  = os.path.dirname(self.file_path)
        script_name = os.path.basename(self.file_path)
        args_raw    = self.args_var.get().strip()

        parts = [f"cd {script_dir!r}"]

        # Venv activation
        if self.venv_enabled.get():
            vdir = self.venv_path.get().strip()
            if not vdir:
                self._log(
                    "[ERROR] VENV is ON but no path set!\n"
                    "        → Click [AUTO-DETECT] or [BROWSE] next to the toggle.\n",
                    "error")
                return
            activate = os.path.join(vdir, "bin", "activate")
            if not os.path.isfile(activate):
                self._log(
                    f"[ERROR] activate script not found:\n"
                    f"        {activate}\n"
                    f"        → Make sure this is a valid venv folder.\n",
                    "error")
                return
            parts.append(f"source {activate!r}")
            venv_python = os.path.join(vdir, "bin", "python3")
            python_bin  = venv_python if os.path.isfile(venv_python) else "python3"
        else:
            python_bin = "python3"

        run_cmd = f"{python_bin} {script_name!r}"
        if args_raw:
            run_cmd += f" {args_raw}"
        parts.append(run_cmd)

        # Use semicolons so the 'read' always runs even if the script errors/crashes
        # Keep terminal open: print exit code then wait for Enter
        hold_parts = [
            'EXIT=$?',
            'echo ""',
            'echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"',
            'echo "  Exited with code: $EXIT  |  Press Enter to close."',
            'read -r _'
        ]
        # Main parts use && (fail fast), then ; for the hold section
        shell_cmd = " && ".join(parts) + " ; " + " ; ".join(hold_parts)
        title     = f"PyLaunch ☠ {script_name}"
        cmd       = build_terminal_cmd(self.terminal, shell_cmd, title)

        try:
            subprocess.Popen(cmd, start_new_session=True)
            venv_tag = f" + venv({os.path.basename(self.venv_path.get())})" \
                       if self.venv_enabled.get() else ""
            display  = f"python3 {script_name}" + (f" {args_raw}" if args_raw else "")
            self._log(
                f"\n[LAUNCHED{venv_tag}]\n"
                f"  $ {display}\n"
                f"  ↳ opened in {self.terminal}\n",
                "cmd"
            )
            self.status_lbl.configure(
                text=f"  Launched in {self.terminal}{venv_tag}")
        except Exception as ex:
            self._log(f"[ERROR] Could not open terminal: {ex}\n", "error")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _log(self, text, tag="success"):
        self.log.configure(state=tk.NORMAL)
        self.log.insert(tk.END, text, tag)
        self.log.see(tk.END)
        self.log.configure(state=tk.DISABLED)

    def _clear_log(self):
        self.log.configure(state=tk.NORMAL)
        self.log.delete("1.0", tk.END)
        self.log.configure(state=tk.DISABLED)

    def _save(self):
        save_config({
            "venv_enabled": self.venv_enabled.get(),
            "venv_path": self.venv_path.get()
        })

    def _on_close(self):
        self._save()
        self.root.destroy()


# ─── GUI detection ───────────────────────────────────────────────────────────
# Keywords that indicate a script has its own GUI window
# Silent GUI apps — run in background, no terminal needed
GUI_IMPORTS = {
    "tkinter", "tk", "ttk",           # Tkinter
    "PyQt5", "PyQt6", "PySide2",      # Qt
    "PySide6", "QtWidgets", "QApplication",
    "wx",                              # wxPython
    "pygame",                          # Pygame
    "pyglet",                          # Pyglet
    "kivy",                            # Kivy
    "gi.repository", "Gtk", "gtk",     # GTK
    "glfw",                            # OpenGL / GLFW
    "dearpygui",                       # Dear PyGui
    "customtkinter",                   # CustomTkinter
    "toga",                            # Toga (BeeWare)
    "flet",                            # Flet
        # "flask", "FastAPI", "uvicorn",   Web servers (open browser)
}

# Web servers — need terminal open to show URL + logs, Ctrl+C to stop
WEB_SERVER_IMPORTS = {
    "flask", "Flask",                  # Flask
    "fastapi", "FastAPI",              # FastAPI
    "uvicorn",                         # Uvicorn (ASGI)
    "django",                          # Django
    "aiohttp",                         # aiohttp
    "tornado",                         # Tornado
    "starlette",                       # Starlette
    "bottle",                          # Bottle
    "falcon",                          # Falcon
    "streamlit",                       # Streamlit
    "dash",                            # Plotly Dash
    "gradio",                          # Gradio (ML UIs)
    "panel",                           # Panel
}

def _scan_imports(file_path, keyword_set):
    """Scan first 120 lines for any import matching keyword_set."""
    try:
        with open(file_path, "r", errors="ignore") as f:
            source = "".join(f.readline() for _ in range(120))
        for kw in keyword_set:
            if f"import {kw}" in source or f"from {kw}" in source:
                return True
    except Exception:
        pass
    return False

def is_gui_script(file_path):
    return _scan_imports(file_path, GUI_IMPORTS)

def is_web_server(file_path):
    return _scan_imports(file_path, WEB_SERVER_IMPORTS)


# ─── Venv prompt dialog ──────────────────────────────────────────────────────
class VenvPrompt:
    """
    Small popup shown when a script is opened but no venv is configured.
    User can: set venv path, run without venv, or cancel.
    Returns: ("venv", path) | ("system", None) | ("cancel", None)
    """
    def __init__(self, script_name):
        self.result = ("cancel", None)
        self.root   = tk.Tk()
        self.root.title("PyLaunch — Venv Setup")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        # Center
        self.root.update_idletasks()
        w, h = 480, 260
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

        self._build(script_name)
        self.root.protocol("WM_DELETE_WINDOW", self._cancel)

    def _build(self, script_name):
        # Top accent bar
        tk.Frame(self.root, bg=RED, height=3).pack(fill=tk.X)

        # Header
        hdr = tk.Frame(self.root, bg=BG2)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text="☠  PyLaunch", font=("Courier New", 13, "bold"),
                 bg=BG2, fg=RED_GLOW, padx=14, pady=10).pack(side=tk.LEFT)
        tk.Label(hdr, text="venv not configured",
                 font=("Courier New", 9), bg=BG2, fg=TEXT_DIM).pack(side=tk.LEFT)

        tk.Frame(self.root, bg=BORDER, height=1).pack(fill=tk.X)

        # Body
        body = tk.Frame(self.root, bg=BG, padx=16, pady=12)
        body.pack(fill=tk.BOTH, expand=True)

        tk.Label(body,
                 text=f"Opening:  {script_name}",
                 font=("Courier New", 9, "bold"), bg=BG, fg=TEXT,
                 anchor="w").pack(fill=tk.X, pady=(0, 6))

        tk.Label(body,
                 text="No venv path is set. Choose how to run:",
                 font=("Courier New", 9), bg=BG, fg=TEXT_DIM,
                 anchor="w").pack(fill=tk.X, pady=(0, 10))

        # Venv path row
        path_row = tk.Frame(body, bg=BG)
        path_row.pack(fill=tk.X, pady=(0, 6))
        tk.Label(path_row, text="Venv path:", font=("Courier New", 9),
                 bg=BG, fg=TEXT_DIM, width=10, anchor="w").pack(side=tk.LEFT)
        self.path_var = tk.StringVar()
        self.path_entry = tk.Entry(
            path_row, textvariable=self.path_var,
            bg=BG3, fg=CYAN, insertbackground=CYAN,
            relief=tk.FLAT, font=("Courier New", 9), width=28,
            highlightthickness=1, highlightbackground=BORDER,
            highlightcolor=RED)
        self.path_entry.pack(side=tk.LEFT, ipady=3, padx=(0, 6))
        self._lbl_btn(path_row, "[BROWSE]", self._browse,
                      fg=CYAN, font=("Courier New", 8)).pack(side=tk.LEFT)

        # Auto-detect row
        detect_row = tk.Frame(body, bg=BG)
        detect_row.pack(fill=tk.X, pady=(0, 12))
        self._lbl_btn(detect_row, "[AUTO-DETECT]", self._auto_detect,
                      fg=YELLOW, font=("Courier New", 8)).pack(side=tk.LEFT)
        self.detect_lbl = tk.Label(detect_row, text="", font=("Courier New", 8),
                                   bg=BG, fg=TEXT_DIM)
        self.detect_lbl.pack(side=tk.LEFT, padx=8)

        # Buttons
        btn_row = tk.Frame(body, bg=BG)
        btn_row.pack(fill=tk.X)
        self._lbl_btn(btn_row, "▶  USE VENV + RUN", self._use_venv,
                      bg=RED_DIM, fg="#fff", hover_bg=RED,
                      padx=14, pady=7,
                      font=("Courier New", 10, "bold")).pack(side=tk.LEFT, padx=(0, 8))
        self._lbl_btn(btn_row, "RUN WITHOUT VENV", self._use_system,
                      bg=BG3, fg=TEXT_DIM, padx=12, pady=7,
                      font=("Courier New", 9)).pack(side=tk.LEFT, padx=(0, 8))
        self._lbl_btn(btn_row, "CANCEL", self._cancel,
                      fg=TEXT_DIM, font=("Courier New", 9)).pack(side=tk.LEFT)

        # Remember checkbox
        self.remember = tk.BooleanVar(value=True)
        tk.Checkbutton(body, text=" Remember venv path for this project",
                       variable=self.remember,
                       bg=BG, fg=TEXT_DIM, selectcolor=BG3,
                       activebackground=BG, activeforeground=TEXT,
                       font=("Courier New", 8)).pack(anchor="w", pady=(8, 0))

    def _lbl_btn(self, parent, text, cmd, bg=BG3, fg=TEXT,
                 hover_bg="#222", padx=8, pady=4, font=None):
        font = font or ("Courier New", 9)
        b = tk.Label(parent, text=text, bg=bg, fg=fg, font=font,
                     padx=padx, pady=pady, cursor="hand2", relief=tk.FLAT)
        b.bind("<Enter>", lambda e: b.configure(bg=hover_bg, fg=RED_GLOW))
        b.bind("<Leave>", lambda e: b.configure(bg=bg, fg=fg))
        b.bind("<Button-1>", lambda e: cmd())
        return b

    def _browse(self):
        d = filedialog.askdirectory(title="Select venv folder",
                                    parent=self.root)
        if d:
            if os.path.isfile(os.path.join(d, "bin", "activate")):
                self.path_var.set(d)
                self.detect_lbl.configure(text="✔ valid venv", fg=GREEN)
            else:
                self.detect_lbl.configure(text="✘ no activate found", fg="#ff4444")

    def _auto_detect(self):
        # Search common venv names in home + current dir
        bases = [os.path.expanduser("~"),
                 os.path.join(os.path.expanduser("~"), "QRLJacking", "QRLJacker")]
        for base in bases:
            for name in ["venv", ".venv", "env", ".env", "virtualenv"]:
                c = os.path.join(base, name)
                if os.path.isfile(os.path.join(c, "bin", "activate")):
                    self.path_var.set(c)
                    self.detect_lbl.configure(
                        text=f"✔ found: {name}", fg=GREEN)
                    return
        self.detect_lbl.configure(text="✘ nothing found", fg="#ff4444")

    def _use_venv(self):
        p = self.path_var.get().strip()
        if not p:
            self.detect_lbl.configure(text="✘ set a path first", fg="#ff4444")
            return
        if not os.path.isfile(os.path.join(p, "bin", "activate")):
            self.detect_lbl.configure(text="✘ invalid venv", fg="#ff4444")
            return
        if self.remember.get():
            save_config({"venv_enabled": True, "venv_path": p})
        self.result = ("venv", p)
        self.root.destroy()

    def _use_system(self):
        self.result = ("system", None)
        self.root.destroy()

    def _cancel(self):
        self.result = ("cancel", None)
        self.root.destroy()

    def ask(self):
        self.root.mainloop()
        return self.result


# ─── Smart run (no GUI launcher) ─────────────────────────────────────────────
def run_headless(file_path):
    """
    Called when a .py file is passed as argument (double-click / Open With).
    - If venv not configured → shows a small prompt asking what to do
    - GUI scripts (tkinter, pygame, Qt…) → run silently, no terminal
    - Console scripts → open terminal window, keep it open after exit
    """
    cfg      = load_config()
    venv_on  = cfg.get("venv_enabled", False)
    venv_dir = cfg.get("venv_path", "").strip()

    script_dir  = os.path.dirname(file_path)
    script_name = os.path.basename(file_path)

    # ── Venv check: show prompt if venv is ON but path missing/invalid ────────
    needs_prompt = venv_on and (
        not venv_dir or
        not os.path.isfile(os.path.join(venv_dir, "bin", "activate"))
    )
    # Also prompt if this is a first-ever run (no config at all) for console scripts
    first_run = not os.path.isfile(CONFIG_PATH)

    if needs_prompt or first_run:
        prompt = VenvPrompt(script_name)
        action, chosen_path = prompt.ask()

        if action == "cancel":
            return
        elif action == "venv":
            venv_on  = True
            venv_dir = chosen_path
        elif action == "system":
            venv_on  = False
            venv_dir = ""

    # ── Resolve python binary + env ───────────────────────────────────────────
    env_vars   = os.environ.copy()
    python_bin = "python3"

    if venv_on and venv_dir:
        venv_py = os.path.join(venv_dir, "bin", "python3")
        if os.path.isfile(venv_py):
            python_bin = venv_py
        env_vars["VIRTUAL_ENV"] = venv_dir
        env_vars["PATH"] = os.path.join(venv_dir, "bin") + ":" + env_vars.get("PATH", "")
        env_vars.pop("PYTHONHOME", None)

    # ── Detect script type ────────────────────────────────────────────────────
    #   gui        → silent background (tkinter, pygame, Qt, etc.)
    #   web_server → terminal stays open, no hold prompt (Flask, Django, etc.)
    #   console    → terminal stays open, hold after exit (CLI tools, scripts)

    if is_gui_script(file_path):
        # Silent: just launch the window app, no terminal
        subprocess.Popen(
            [python_bin, file_path],
            cwd=script_dir,
            env=env_vars,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )
        return

    # Both web server and console need a terminal
    terminal = find_terminal()
    if not terminal:
        r = tk.Tk(); r.withdraw()
        import tkinter.messagebox as mb
        mb.showerror("PyLaunch", "No terminal found!\nInstall qterminal or xterm.")
        r.destroy()
        return

    parts = [f"cd {script_dir!r}"]
    if venv_on and venv_dir:
        activate = os.path.join(venv_dir, "bin", "activate")
        if os.path.isfile(activate):
            parts.append(f"source {activate!r}")
    parts.append(f"{python_bin} {script_name!r}")

    if is_web_server(file_path):
        # Web server: terminal open, no hold — user closes with Ctrl+C naturally
        # Print a helpful hint showing it's a server
        parts_with_hint = (
            [f"cd {script_dir!r}",
             'echo ""',
             f'echo "  ☠  PyLaunch — Web Server: {script_name}"',
             'echo "  ─────────────────────────────────────────"',
             'echo "  Ctrl+C to stop the server"',
             'echo ""']
            + parts[1:]   # skip duplicate cd
        )
        shell_cmd = " && ".join(parts_with_hint)
        title = f"PyLaunch ☠ {script_name} [server]"
    else:
        # Console script: keep terminal open after exit so user can read output
        hold_parts = [
            'EXIT=$?',
            'echo ""',
            'echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"',
            'echo "  Exited with code: $EXIT  |  Press Enter to close."',
            'read -r _'
        ]
        shell_cmd = " && ".join(parts) + " ; " + " ; ".join(hold_parts)
        title = f"PyLaunch ☠ {script_name}"

    cmd = build_terminal_cmd(terminal, shell_cmd, title)
    subprocess.Popen(cmd, start_new_session=True)


# ─── Entry point ─────────────────────────────────────────────────────────────
def main():
    if len(sys.argv) > 1:
        a = sys.argv[1]
        if a.endswith(".py") and os.path.isfile(a):
            run_headless(os.path.abspath(a))
            return

    # No argument → open GUI launcher
    root = tk.Tk()
    PyLaunchApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
