#!/bin/sh
# Steam launch options: /home/YOU/pomiary/klatki.sh %command%
# Records frames (MangoHud) and temperatures (rejestruj.py) while the game runs.
dir="$HOME/pomiary"
log="autostart_log=5,log_duration=0,log_interval=0,output_folder=$dir"
if [ -f "$dir/pelna-nakladka" ]; then
    export MANGOHUD_CONFIG="read_cfg,$log"
else
    # light overlay: no external commands, no graphs
    export MANGOHUD_CONFIG="fps,cpu_temp,gpu_temp,frame_timing=0,toggle_hud=Shift_R+F12,$log"
fi
systemd-run --user --unit=pomiary --collect python3 "$dir/rejestruj.py" >/dev/null 2>&1 && ours=1
mangohud "$@"
code=$?
[ -n "$ours" ] && systemctl --user stop pomiary
exit $code
