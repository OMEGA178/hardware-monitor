**English** · [Polski](README.pl.md)

# Hardware monitor

A desktop widget for [end4-pC](https://github.com/pctrade/end4-pC) with an optional game performance recorder.

![Hardware monitor](docs/monitor-en.gif)

*Load, temperatures, network, disk, partition and process data in the animation are examples.*

- [Widget](#widget)
- [Install](#install)
- [Performance recorder](#performance-recorder-optional)
- [Requirements](#requirements)
- [Tested on](#tested-on)

## Widget
| Section | What it shows |
|---|---|
| Gauges | CPU, GPU, RAM, VRAM and system disk, with temperatures, clocks and power |
| Charts | load, temperatures, network and disk transfers |
| CPU threads | load and clock of every thread |
| Processes and partitions | top CPU and RAM users, space on mounted partitions |
| Graphics card | hotspot and memory temperature, power limit, voltage, fan, PCIe link |
| Cooling and sensors | fan and pump speeds, drive, RAM and board temperatures |
| Computer | motherboard, BIOS, load average, packages, network link, drives |

- The gauges animate at 24 Hz, readings arrive twice per second.
- The per-thread bars show a percentage; their height uses a square-root scale so that low loads stay visible.
- The widget does not read or show your IP address.
- The size follows the screen: 100% at 1440 px height, 75% at 1080p, 150% at 4K.

## Install
```sh
git clone https://github.com/OMEGA178/hardware-monitor
cd hardware-monitor
./install.sh en      # or: ./install.sh pl
```
Restart the shell (Ctrl+Super+R), add the resources widget, hover it and pick **Advanced view**.

The installer asks whether to add the recorder. Without a yes only the widget is installed. The recorder alone: `./recorder/install.sh en`.

## Performance recorder (optional)
Records game frames (MangoHud) together with temperatures and system load, then compares sessions. With the recorder installed the widget shows **Record**, **Compare** and **Menu** buttons.

![Recorder menu](docs/menu-en.png)

*Features are added all the time, so the menu may look different from the screenshots.*

### Results
Average FPS, 1% and 0.1% lows, median frame time, stutters per minute, temperatures, clocks, power, memory and the cost of the recorder itself. Green means better, red means worse (differences over 2%). Each section has a one-line explanation. Esc goes back one step, q closes the menu. "Frames" longer than 5 s (a suspended or minimised game) are left out.

![Comparison of two sessions](docs/results-en.png)

*Sample data.*

Compare the last two sessions, or tick **2 to 4** of your own. With three or four, the sessions stand side by side and colours compare each with the oldest one.

![Comparison of four sessions](docs/compare4-en.png)

*Sample data.*

**Last four sessions** compares up to four of the newest recordings. In **Chosen sessions**, Enter ticks a session and P compares.

### Keeping recordings
The menu can delete recordings older than 7–90 days, or keep only the newest 5–50 sessions. Both are off by default. If a setting would delete existing files, the menu asks first; deleted files cannot be restored. Cleanup runs after a game and when the menu opens.

### Automatic recording
- **Every Steam game**: one switch in the menu.
- **Choose games**: tick games on the list of installed ones.

![Choosing games](docs/games-en.png)

*Sample game names.*

Recording starts and stops with the game. A small user service (`rejestrator-steam`) adds `klatki.sh` to the Steam launch options of the chosen games and keeps your other options. Steam overwrites that file while it runs, so **close Steam once** after choosing new games. To turn the service off: `systemctl --user disable --now rejestrator-steam`.

### Manual setup (without the list)
1. Paste the line from the menu ("Game setup") into Steam (Properties → Launch options): `/home/YOU/pomiary/klatki.sh %command%`.
2. Play. Files go to `~/pomiary`.
3. After the second session compare them from the menu or with `porownaj` (`~/.local/bin`).

### In-game overlay
| Mode | On screen |
|---|---|
| light (default) | FPS and temperatures |
| full | your MangoHud config |
| off | nothing; frames and temperatures are still recorded |

Right Shift + F12 hides or shows it. The change applies from the next game start. Games with anti-cheat have not been checked with the overlay; choose them at your own risk.

The overlay cost test uses `glxgears`, so treat its result as an estimate.

## Requirements
- Widget: Linux with end4-pC, an AMD CPU and AMD GPU,; the widget scales with the screen. Intel CPU temperature is read too; NVIDIA GPU readings are not supported. Package counts need `rpm`.
- Recorder: MangoHud, Python 3, an AMD card, a terminal (kitty, foot, alacritty or konsole); `glxgears` for the cost test. The installer adds a window rule for the menu to `~/.config/hypr/custom/rules.lua` (backup: `rules.lua.before-recorder`).

## Tested on
- Fedora 45, Hyprland 0.57.2, quickshell-git 0.3.2, [end4-pC](https://github.com/pctrade/end4-pC)
- AMD Ryzen 7 9800X3D, Radeon RX 7900 XT/XTX, ASUS ROG STRIX X870-A GAMING WIFI
- Screen 3440x1440

## License
GPL-3.0, like end4-pC.
