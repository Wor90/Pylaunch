<div align="center">

```
██████╗ ██╗   ██╗██╗      █████╗ ██╗   ██╗███╗   ██╗ ██████╗██╗  ██╗
██╔══██╗╚██╗ ██╔╝██║     ██╔══██╗██║   ██║████╗  ██║██╔════╝██║  ██║
██████╔╝ ╚████╔╝ ██║     ███████║██║   ██║██╔██╗ ██║██║     ███████║
██╔═══╝   ╚██╔╝  ██║     ██╔══██║██║   ██║██║╚██╗██║██║     ██╔══██║
██║        ██║   ███████╗██║  ██║╚██████╔╝██║ ╚████║╚██████╗██║  ██║
╚═╝        ╚═╝   ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝╚═╝  ╚═╝
```

# ☠ PyLaunch — Kali Python Runner

**The smartest way to run `.py` files on Kali Linux.**  
Double-click any Python script. PyLaunch figures out the rest.

![Python](https://img.shields.io/badge/Python-3.6%2B-red?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Kali%20Linux-red?style=flat-square&logo=linux&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-darkred?style=flat-square)
![GUI](https://img.shields.io/badge/GUI-Tkinter-red?style=flat-square)

</div>

---

## 🔥 What is PyLaunch?

Tired of opening a terminal and typing `python3 script.py` every single time?

PyLaunch is a **GUI launcher for Python scripts** on Kali Linux with a full hacker aesthetic — red & black theme, matrix-green terminal output, and zero friction. Once installed, you can:

- **Double-click** any `.py` file to run it instantly
- **Right-click → Open With → PyLaunch** on any `.py` file
- Use the **GUI** to browse, configure venv, and launch with one click
- It **auto-detects** if your script is a GUI app, web server, or CLI tool and handles each one differently

---

## 🧠 Smart Script Detection

PyLaunch doesn't blindly open a terminal for every script. It reads the first 120 lines of your file and decides:

| Your Script | Detected As | What Happens |
|---|---|---|
| `calculator.py` (uses tkinter/pygame/Qt) | **GUI App** | Runs silently in background — just the window appears |
| `app.py` (uses Flask/Django/FastAPI) | **Web Server** | Terminal opens, shows URL + logs, stays open until `Ctrl+C` |
| `qrljacker.py` (CLI/console tool) | **Console App** | Terminal opens, runs, stays open after exit with exit code |

### Detected GUI Frameworks (silent run)
`tkinter` · `PyQt5/6` · `PySide2/6` · `pygame` · `wx` · `kivy` · `pyglet` · `customtkinter` · `GTK` · `glfw` · `dearpygui` · `flet` · `toga`

### Detected Web Servers (terminal with logs)
`flask` · `django` · `fastapi` · `uvicorn` · `streamlit` · `dash` · `gradio` · `aiohttp` · `tornado` · `bottle` · `starlette` · `panel`

---

## ⚙️ Features

- **☠ Hacker theme** — red & black with matrix-green output, Courier New font throughout
- **🖥️ New terminal window** — scripts always open in a fresh terminal, never embedded
- **🔁 Venv toggle** — one click to enable/disable virtual environment for any script
- **🔍 Auto-detect venv** — scans your project folder and parent for `venv/`, `.venv/`, `env/` automatically
- **💾 Persistent config** — remembers your venv path and settings between sessions (`~/.config/pylaunch/config.json`)
- **❓ First-run venv prompt** — if no venv is configured, a smart popup asks what to do before running
- **📡 Multi-terminal support** — works with qterminal, gnome-terminal, xterm, xfce4-terminal, konsole, alacritty, kitty, and more
- **🚀 Right-click integration** — registers as an `Open With` handler for all `.py` files via `.desktop` entry
- **⚡ Zero GUI for direct runs** — double-clicking a `.py` file never opens the PyLaunch GUI, just runs the script

---

## 📁 Project Structure

```
PyLaunch/
├── pylaunch.py      # Main application — GUI launcher + headless runner
├── install.sh       # Installer script — sets up system integration
└── README.md        # This file
```

---

## 🛠️ Installation

### Requirements

- Kali Linux (or any Debian-based distro)
- Python 3.6+
- `tkinter` (usually pre-installed: `sudo apt install python3-tk`)
- A terminal emulator (`qterminal` recommended on Kali)

### Step 1 — Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/PyLaunch.git
cd PyLaunch
```

### Step 2 — Run the installer

```bash
chmod +x install.sh
./install.sh
```

The installer does the following automatically:

1. Copies `pylaunch.py` → `~/.local/bin/pylaunch.py`
2. Creates a `pylaunch` shell command → `~/.local/bin/pylaunch`
3. Adds `~/.local/bin` to your `$PATH` in `~/.bashrc` (if not already there)
4. Creates a `.desktop` entry → `~/.local/share/applications/pylaunch.desktop`
5. Registers `text/x-python` MIME type via `xdg-mime` and `mimeapps.list`

### Step 3 — Reload your shell

```bash
source ~/.bashrc
```

That's it. ✅

---

## 🚀 Usage

### Option 1 — Open the GUI launcher

```bash
pylaunch
```

Browse to any `.py` file, configure your venv, and hit **RUN IN TERMINAL**.

### Option 2 — Pass a file directly (no GUI)

```bash
pylaunch myscript.py
```

Skips the GUI entirely. Detects script type and runs it the right way.

### Option 3 — Right-click any `.py` file in your file manager

```
Right-click script.py → Open With → PyLaunch
```

Instantly runs the script. No GUI, no waiting.

### Option 4 — Set as default app (double-click)

In your file manager, right-click any `.py` file:
```
Properties → Open With → PyLaunch → Set as Default
```

Now every double-click on a `.py` file runs it instantly via PyLaunch.

---

## 🔁 Venv (Virtual Environment) Support

PyLaunch has first-class venv support. Here's how it works:

### Setting up venv in the GUI

1. Open PyLaunch: `pylaunch`
2. Find the **VENV** row with the toggle switch
3. Click **[AUTO-DETECT]** — PyLaunch scans for `venv/`, `.venv/`, `env/` in your project folder
4. Or click **[BROWSE]** to manually pick your venv folder
5. Toggle the switch **ON**
6. Your choice is saved permanently — no need to set it again

### How venv works on direct runs (double-click / Open With)

When you open a `.py` file directly:

- If venv is already configured → activates automatically, no popup
- If venv is ON but path is missing/broken → a small prompt appears asking you to set it
- If it's your first ever run → same prompt appears, giving you the choice upfront

The prompt looks like this:

```
┌─────────────────────────────────────────┐
│ ☠ PyLaunch  venv not configured         │
│                                         │
│ Opening: myscript.py                    │
│ No venv path is set. Choose how to run: │
│                                         │
│ Venv path: [________________] [BROWSE]  │
│ [AUTO-DETECT]                           │
│                                         │
│ [▶ USE VENV + RUN] [RUN WITHOUT VENV]  │
│ ☑ Remember venv path for this project  │
└─────────────────────────────────────────┘
```

Check **"Remember venv path"** and you'll never see the popup again for future runs.

---

## 🖥️ Supported Terminal Emulators

PyLaunch auto-detects whichever terminal you have installed (in priority order):

| Terminal | Notes |
|---|---|
| `qterminal` | ✅ Default on Kali — recommended |
| `gnome-terminal` | ✅ Uses `--wait` + `exec bash` to stay open |
| `xterm` | ✅ Fallback, always available |
| `xfce4-terminal` | ✅ Uses `--hold` flag |
| `konsole` | ✅ Uses `--noclose` flag |
| `alacritty` | ✅ Supported |
| `kitty` | ✅ Supported |
| `lxterminal` | ✅ Supported |
| `mate-terminal` | ✅ Supported |
| `terminator` | ✅ Supported |
| `tilix` | ✅ Supported |

---

## ⚙️ Configuration

PyLaunch stores its config at:

```
~/.config/pylaunch/config.json
```

Example config file:

```json
{
  "venv_enabled": true,
  "venv_path": "/home/thor/QRLJacking/QRLJacker/venv"
}
```

You can edit this manually or use the GUI. To reset everything:

```bash
rm ~/.config/pylaunch/config.json
```

---

## 🗑️ Uninstall

```bash
rm ~/.local/bin/pylaunch
rm ~/.local/bin/pylaunch.py
rm ~/.local/share/applications/pylaunch.desktop
rm -rf ~/.config/pylaunch
update-desktop-database ~/.local/share/applications
```

---

## 🤝 Contributing

Pull requests are welcome. For major changes, open an issue first.

1. Fork the repo
2. Create your branch: `git checkout -b feature/my-feature`
3. Commit: `git commit -m "Add my feature"`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — do whatever you want with it.

---

<div align="center">

Made for Kali Linux ☠ by a hacker, for hackers.

</div>
