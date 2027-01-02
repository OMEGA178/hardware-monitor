#!/usr/bin/env bash
# Usage: ./install.sh [en|pl]  - installs the performance recorder into ~/pomiary
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
dir=$HOME/pomiary
mkdir -p "$dir" "$HOME/.local/bin"
cp "$here"/{rejestruj.py,porownaj.py,menu.py,steam.py,menu.sh,klatki.sh} "$dir/"
chmod +x "$dir"/{porownaj.py,menu.sh,klatki.sh}
echo "${1:-en}" > "$dir/lang"
ln -sf "$dir/porownaj.py" "$HOME/.local/bin/porownaj"
# Hyprland (end4-pC): open the menu as a large centred window
rules=$HOME/.config/hypr/custom/rules.lua
if [[ -f $rules ]] && ! grep -q perf-recorder "$rules"; then
    cp "$rules" "$rules.before-recorder"
    cat >> "$rules" <<'LUA'

-- performance recorder menu: large centred window
hl.window_rule({ match = { class = "^perf-recorder$" }, float = true })
hl.window_rule({ match = { class = "^perf-recorder$" }, size = { "(monitor_w*0.40)", "(monitor_h*0.76)" } })
hl.window_rule({ match = { class = "^perf-recorder$" }, center = true })
hl.window_rule({ match = { class = "^perf-recorder$" }, opacity = "1.0 override 1.0 override" })
LUA
    command -v hyprctl >/dev/null && hyprctl reload >/dev/null || true
fi
echo "Recorder installed in $dir"
command -v mangohud >/dev/null || echo "Frame recording needs MangoHud: sudo dnf install mangohud"
