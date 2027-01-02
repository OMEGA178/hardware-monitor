#!/bin/sh
# opens the menu in the first terminal found
menu="$HOME/pomiary/menu.py"
title="Performance recorder"
[ "$(cat "$HOME/pomiary/lang" 2>/dev/null)" = pl ] && title="Rejestrator wydajności"
for term in kitty foot alacritty konsole; do
    command -v "$term" >/dev/null || continue
    case $term in
        kitty) exec kitty --class perf-recorder --title "$title" -o initial_window_width=90c -o initial_window_height=36c -o remember_window_size=no -o window_padding_width=12 -o background_opacity=1 -o background='#181920' -o foreground='#d7dae6' -o cursor='#d7dae6' python3 "$menu" "$@" ;;
        foot) exec "$term" python3 "$menu" "$@" ;;
        *) exec "$term" -e python3 "$menu" "$@" ;;
    esac
done
