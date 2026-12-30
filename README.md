**English** · [Polski](README.pl.md)

# Hardware monitor

A desktop widget for [end4-pC](https://github.com/pctrade/end4-pC): CPU, GPU, RAM, disks, network, per-thread load, fans and temperatures.

The gauges animate at 24 Hz and readings arrive twice per second. The per-thread CPU bars show a percentage, and their height uses a square-root scale so that low loads stay visible.

![Hardware monitor](docs/monitor-en.png)

*Network, partition and process data in the screenshot are examples.*

## Install
```sh
./install.sh en
```
Restart the shell (Ctrl+Super+R), add the resources widget, hover it and pick **Advanced view**.

## Performance recorder (optional)
Records game frames (MangoHud) together with temperatures and system load, then compares sessions: FPS, 1% and 0.1% lows, stutters per minute, temperatures and the cost of the overlay itself. The installer asks whether to install it; without a yes only the widget is installed.

| ![Menu](docs/menu-en.png) |
|---|

The widget then shows **Record**, **Compare** and **Menu** buttons.

1. Once per game, paste the line from the menu ("Game setup") into Steam (Properties → Launch options): `/home/YOU/pomiary/klatki.sh %command%`.
2. Play. Recording starts by itself, files go to `~/pomiary`.
3. After the second session compare them from the menu or with `porownaj` (`~/.local/bin`).

The in-game overlay is light by default (FPS and temperatures); the menu switches to the full one from your MangoHud config. The overlay cost test uses `glxgears`, so treat its result as an estimate.

Needs: MangoHud, Python 3, an AMD card, a terminal (kitty, foot, alacritty or konsole); `glxgears` for the cost test. The installer adds a window rule for the menu to `~/.config/hypr/custom/rules.lua` (backup: `rules.lua.before-recorder`). The recorder alone: `./recorder/install.sh en`.

## Best suited for
Linux with end4-pC, an AMD CPU and AMD GPU, and a wide screen (the widget is 1080 px wide). Intel CPU temperature is read too; NVIDIA GPU readings are not supported. Package counts need `rpm`.

## Tested on
- Fedora 45, Hyprland 0.57.2, quickshell-git 0.3.2, [end4-pC](https://github.com/pctrade/end4-pC)
- AMD Ryzen 7 9800X3D, Radeon RX 7900 XT/XTX, ASUS ROG STRIX X870-A GAMING WIFI
- Screen 3440x1440

## License
GPL-3.0, like end4-pC.
