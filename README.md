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

## Best suited for
Linux with end4-pC, an AMD CPU and AMD GPU, and a wide screen (the widget is 1080 px wide). Intel CPU temperature is read too; NVIDIA GPU readings are not supported. Package counts need `rpm`.

## Tested on
- Fedora 45, Hyprland 0.57.2, quickshell-git 0.3.2, [end4-pC](https://github.com/pctrade/end4-pC)
- AMD Ryzen 7 9800X3D, Radeon RX 7900 XT/XTX, ASUS ROG STRIX X870-A GAMING WIFI
- Screen 3440x1440

## License
GPL-3.0, like end4-pC.
