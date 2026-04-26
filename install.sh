#!/bin/bash
# ╔══════════════════════════════════════════════════════╗
# ║   PyLaunch Installer — Kali Linux                   ║
# ║   Sets up GUI launcher + right-click "Open With"    ║
# ╚══════════════════════════════════════════════════════╝

RED='\033[0;31m'
BRED='\033[1;31m'
GRN='\033[0;32m'
YLW='\033[1;33m'
DIM='\033[2m'
NC='\033[0m'

echo ""
echo -e "${BRED}  ☠  PyLaunch Installer for Kali Linux  ☠${NC}"
echo -e "${DIM}  ─────────────────────────────────────────${NC}"
echo ""

# ── 1. Determine install location ────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$SCRIPT_DIR/pylaunch.py"
INSTALL_DIR="$HOME/.local/bin"
INSTALL_PATH="$INSTALL_DIR/pylaunch.py"

if [ ! -f "$SRC" ]; then
    echo -e "${RED}[ERROR]${NC} pylaunch.py not found in: $SCRIPT_DIR"
    echo "       Make sure install.sh is in the same folder as pylaunch.py"
    exit 1
fi

mkdir -p "$INSTALL_DIR"

# ── 2. Copy and make executable ───────────────────────────────────────────────
echo -e "${YLW}[1/4]${NC} Installing pylaunch.py → $INSTALL_PATH"
cp "$SRC" "$INSTALL_PATH"
chmod +x "$INSTALL_PATH"

# ── 3. Create wrapper shell script (so it works as a command) ─────────────────
WRAPPER="$INSTALL_DIR/pylaunch"
echo -e "${YLW}[2/4]${NC} Creating wrapper command → $WRAPPER"

cat > "$WRAPPER" << 'WRAPPER_EOF'
#!/bin/bash
python3 "$HOME/.local/bin/pylaunch.py" "$@"
WRAPPER_EOF
chmod +x "$WRAPPER"

# Ensure ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo -e "${DIM}       Adding ~/.local/bin to PATH in ~/.bashrc${NC}"
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    echo -e "${DIM}       (Run: source ~/.bashrc  or open a new terminal)${NC}"
fi

# ── 4. Create .desktop file for right-click "Open With" ───────────────────────
DESKTOP_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="$DESKTOP_DIR/pylaunch.desktop"
mkdir -p "$DESKTOP_DIR"

echo -e "${YLW}[3/4]${NC} Creating desktop entry → $DESKTOP_FILE"

cat > "$DESKTOP_FILE" << DESKTOP_EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=PyLaunch
GenericName=Python Runner
Comment=Run Python scripts with a GUI terminal (Kali hacker theme)
Exec=python3 $INSTALL_PATH %f
Icon=python3
Terminal=false
StartupNotify=true
MimeType=text/x-python;text/x-python3;application/x-python-code;
Categories=Development;Utility;
Keywords=python;run;script;launcher;
StartupWMClass=pylaunch
DESKTOP_EOF

chmod +x "$DESKTOP_FILE"

# ── 5. Register MIME association ──────────────────────────────────────────────
echo -e "${YLW}[4/4]${NC} Registering MIME type for .py files"

# Update desktop database
if command -v update-desktop-database &>/dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null
fi

# Set as default handler for Python files
if command -v xdg-mime &>/dev/null; then
    xdg-mime default pylaunch.desktop text/x-python
    xdg-mime default pylaunch.desktop text/x-python3
    echo -e "${DIM}       xdg-mime association set for text/x-python${NC}"
fi

# Also add to mimeapps.list for file managers
MIMEAPPS="$HOME/.config/mimeapps.list"
mkdir -p "$(dirname "$MIMEAPPS")"

# Function to add mime association if not present
add_mime_assoc() {
    local mime="$1"
    local app="pylaunch.desktop"
    if [ -f "$MIMEAPPS" ]; then
        if grep -q "^\[Default Applications\]" "$MIMEAPPS"; then
            # Check if mime type already has an entry
            if grep -q "^$mime=" "$MIMEAPPS"; then
                # Prepend our app to existing entry
                sed -i "s|^$mime=|$mime=$app;|" "$MIMEAPPS"
            else
                # Add new entry under [Default Applications]
                sed -i "/^\[Default Applications\]/a $mime=$app" "$MIMEAPPS"
            fi
        else
            echo -e "\n[Default Applications]\n$mime=$app" >> "$MIMEAPPS"
        fi
    else
        cat > "$MIMEAPPS" << MIME_EOF
[Default Applications]
$mime=$app
MIME_EOF
    fi
}

add_mime_assoc "text/x-python"
add_mime_assoc "text/x-python3"
add_mime_assoc "application/x-python-code"

# ── Done ──────────────────────────────────────────────────────────────────────
echo ""
echo -e "${BRED}  ─────────────────────────────────────────${NC}"
echo -e "${GRN}  ✔  PyLaunch installed successfully!${NC}"
echo -e "${BRED}  ─────────────────────────────────────────${NC}"
echo ""
echo -e "  ${YLW}Usage:${NC}"
echo -e "  ${DIM}•${NC} Terminal:      ${GRN}pylaunch${NC}  (opens GUI file browser)"
echo -e "  ${DIM}•${NC} Terminal:      ${GRN}pylaunch myscript.py${NC}  (opens + auto-runs)"
echo -e "  ${DIM}•${NC} File manager:  Right-click any ${GRN}.py${NC} file → Open With → ${GRN}PyLaunch${NC}"
echo -e "  ${DIM}•${NC} File manager:  Double-click if set as default app"
echo ""
echo -e "  ${DIM}Note: If 'pylaunch' command isn't found, run:${NC}"
echo -e "        ${GRN}source ~/.bashrc${NC}  ${DIM}(or open a new terminal)${NC}"
echo ""
