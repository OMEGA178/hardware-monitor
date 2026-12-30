#!/usr/bin/env python3
"""Zapisuje co 1 s obciazenie i temperatury do CSV."""
import csv, glob, os, resource, time

def czytaj(p, dziel=1):
    try:
        with open(p) as f:
            return round(int(f.read()) / dziel, 1)
    except (OSError, ValueError):
        return ""

def hwmon(nazwa, gdzie="/sys/class/hwmon/hwmon*"):
    for d in glob.glob(gdzie):
        try:
            if open(d + "/name").read().strip() == nazwa:
                return d
        except OSError:
            pass
    return "/brak"

def moj_cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime

def cpu():
    w = {}
    for l in open("/proc/stat"):
        if l.startswith("cpu"):
            n, *v = l.split()
            v = list(map(int, v[:8]))
            w[n] = (sum(v), v[3] + v[4])
    return w

def proc_uzycie(a, b):
    calosc = b[0] - a[0]
    return round(100 * (1 - (b[1] - a[1]) / calosc), 1) if calosc else 0.0

# karta dedykowana = ta z najwieksza iloscia VRAM
gpu = max(glob.glob("/sys/class/drm/card[0-9]/device"),
          key=lambda d: czytaj(d + "/mem_info_vram_total") or 0)
gh = glob.glob(gpu + "/hwmon/hwmon*")[0]
plik = os.path.expanduser(time.strftime("~/pomiary/komputer_%Y-%m-%d_%H-%M-%S.csv"))
pola = ["czas", "cpu_%", "cpu_najbardziej_obciazony_watek_%", "cpu_mhz_max", "cpu_temp_C",
        "gpu_%", "gpu_mhz", "gpu_mem_mhz", "gpu_temp_C", "gpu_hotspot_C", "gpu_mem_temp_C",
        "gpu_W", "gpu_wentylator_rpm", "vram_GB", "ram_GB", "swap_GB", "ciecz_C",
        "rejestrator_cpu_%", "rejestrator_MB"]

with open(plik, "w", newline="", buffering=1) as f:
    out = csv.writer(f)
    out.writerow(pola)
    przed = cpu()
    k10, ryu = hwmon("k10temp"), hwmon("rog_ryujin")
    zegary = glob.glob("/sys/devices/system/cpu/cpu[0-9]*/cpufreq/scaling_cur_freq")
    moje, chwila = moj_cpu(), time.monotonic()
    while True:
        time.sleep(1)
        teraz = cpu()
        m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
        mhz = [czytaj(p, 1000) for p in zegary]
        teraz_moje, teraz_chwila = moj_cpu(), time.monotonic()
        narzut = round(100 * (teraz_moje - moje) / max(0.001, teraz_chwila - chwila), 2)
        moje, chwila = teraz_moje, teraz_chwila
        out.writerow([
            time.strftime("%H:%M:%S"),
            proc_uzycie(przed["cpu"], teraz["cpu"]),
            max(proc_uzycie(przed[n], teraz[n]) for n in teraz if n != "cpu" and n in przed),
            max((x for x in mhz if x != ""), default=""),
            czytaj(k10 + "/temp1_input", 1000),
            czytaj(gpu + "/gpu_busy_percent"),
            czytaj(gh + "/freq1_input", 1e6),
            czytaj(gh + "/freq2_input", 1e6),
            czytaj(gh + "/temp1_input", 1000),
            czytaj(gh + "/temp2_input", 1000),
            czytaj(gh + "/temp3_input", 1000),
            czytaj(gh + "/power1_average", 1e6) or czytaj(gh + "/power1_input", 1e6),
            czytaj(gh + "/fan1_input"),
            czytaj(gpu + "/mem_info_vram_used", 2**30),
            round((m["MemTotal"] - m["MemAvailable"]) / 2**20, 1),
            round((m["SwapTotal"] - m["SwapFree"]) / 2**20, 1),
            czytaj(ryu + "/temp1_input", 1000),
            narzut,
            round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        ])
        przed = teraz
