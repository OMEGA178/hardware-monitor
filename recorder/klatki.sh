#!/bin/sh
# Steam launch options: /home/YOU/pomiary/klatki.sh %command%
# Records frames (MangoHud) and temperatures (rejestruj.py) while the game runs.
dir="$HOME/pomiary"
log="autostart_log=5,log_duration=0,log_interval=0,output_folder=$dir"
if [ -f "$dir/bez-nakladki" ]; then
    # fully transparent overlay: no_display would stop the logging
    export MANGOHUD_CONFIG="fps,alpha=0,background_alpha=0,text_outline=0,frame_timing=0,toggle_hud=Shift_R+F12,$log"
elif [ -f "$dir/pelna-nakladka" ]; then
    export MANGOHUD_CONFIG="read_cfg,$log"
else
    # light overlay: no external commands, no graphs
    export MANGOHUD_CONFIG="fps,cpu_temp,gpu_temp,frame_timing=0,toggle_hud=Shift_R+F12,$log"
fi
# wybór gier z menu rejestratora: brak pliku = nagrywaj każdą grę z tym skryptem
record=1
if [ -f "$dir/auto" ]; then
    read -r auto < "$dir/auto"
    case " $auto " in
        " all "|*" ${SteamAppId:-none} "*) ;;
        *) record= ;;
    esac
fi
[ -n "$record" ] && systemd-run --user --unit=pomiary --collect python3 "$dir/rejestruj.py" >/dev/null 2>&1 && ours=1
if [ -n "$record" ]; then mangohud "$@"; else "$@"; fi
code=$?
[ -n "$ours" ] && systemctl --user stop pomiary
# delete old recordings as set in the menu (off by default)
python3 "$dir/porownaj.py" --sprzataj >/dev/null 2>&1
exit $code
