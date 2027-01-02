#!/usr/bin/env python3
"""Automatyczne nagrywanie sesji Steam: wybór gier i dopisanie klatki.sh do ich opcji uruchamiania.
  steam.py czekaj   usługa: dopisuje, gdy Steam jest zamknięty (działający Steam nadpisałby plik)"""
import glob, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

DIR = Path(__file__).resolve().parent
STEAM = Path.home() / ".local/share/Steam"
USTAWIENIA = DIR / "auto.json"
FILTR = DIR / "auto"          # czyta klatki.sh: "all" albo numery gier
HAK = f"{DIR}/klatki.sh"
NIE_GRY = re.compile(r"^(Proton\b|Steam Linux Runtime|Steamworks )")

def gry():
    """{appid: nazwa} zainstalowanych gier ze wszystkich bibliotek."""
    out = {}
    biblioteki = re.findall(r'"path"\s+"([^"]+)"', (STEAM / "steamapps/libraryfolders.vdf").read_text())
    for b in biblioteki:
        for f in glob.glob(b + "/steamapps/appmanifest_*.acf"):
            t = Path(f).read_text(errors="ignore")
            i, n = re.search(r'"appid"\s+"(\d+)"', t), re.search(r'"name"\s+"([^"]*)"', t)
            if i and n and not NIE_GRY.match(n[1]):
                out[i[1]] = n[1]
    return dict(sorted(out.items(), key=lambda x: x[1].lower()))

def configi():
    return [Path(p) for p in glob.glob(str(STEAM / "userdata/*/config/localconfig.vdf"))]

def apps_w_pliku(linie):
    """(wiersz zamykający sekcję apps, {appid: [początek, koniec, wiersz LaunchOptions, wartość]})"""
    sciezka, klucz, koniec, apps = [], None, None, {}
    cel = ["userlocalconfigstore", "software", "valve", "steam", "apps"]
    for n, linia in enumerate(linie):
        s = linia.strip()
        m = re.fullmatch(r'"((?:\\.|[^"\\])*)"(?:\s+"((?:\\.|[^"\\])*)")?', s)
        if s == "{":
            sciezka.append((klucz or "").lower())
            if sciezka[:-1] == cel:
                apps[sciezka[-1]] = [n, None, None, ""]
        elif s == "}":
            if sciezka == cel:
                koniec = n
            elif sciezka[:-1] == cel:
                apps[sciezka[-1]][1] = n
            sciezka.pop()
        elif m and m[2] is None:
            klucz = m[1]
        elif m and m[1].lower() == "launchoptions" and sciezka[:-1] == cel:
            apps[sciezka[-1]][2:] = [n, m[2].replace('\\"', '"').replace("\\\\", "\\")]
    return koniec, apps

def z_hakiem(opcje):
    if "klatki.sh" in opcje:
        return opcje
    if "%command%" in opcje:
        return opcje.replace("%command%", HAK + " %command%", 1)
    return f"{HAK} %command% {opcje}".strip()

def ustawienia():
    try:
        return json.loads(USTAWIENIA.read_text())
    except (OSError, ValueError):
        # na start zaznaczone są gry, które mają już rejestrator w opcjach uruchamiania
        maja = set()
        for plik in configi():
            maja |= {i for i, w in apps_w_pliku(plik.read_text(errors="surrogateescape").split("\n"))[1].items()
                     if "klatki.sh" in w[3]}
        return {"wszystkie": False, "gry": sorted(maja)}

def zapisz(u):
    USTAWIENIA.write_text(json.dumps(u))
    FILTR.write_text("all\n" if u["wszystkie"] else " ".join(u["gry"]) + "\n")
    wlacz_usluge()

def wybrane():
    u, zainstalowane = ustawienia(), gry()
    return list(zainstalowane) if u["wszystkie"] else [i for i in u["gry"] if i in zainstalowane]

def brakujace():
    """Wybrane gry, którym trzeba jeszcze dopisać rejestrator."""
    chce, maja = wybrane(), set()
    for plik in configi():
        maja |= {i for i, w in apps_w_pliku(plik.read_text(errors="surrogateescape").split("\n"))[1].items()
                 if "klatki.sh" in w[3]}
    return [i for i in chce if i not in maja]

def steam_dziala():
    return subprocess.run(["pgrep", "-x", "steam"], capture_output=True).returncode == 0

def dopisz():
    for plik in configi():
        linie = plik.read_text(errors="surrogateescape").split("\n")
        zmiana = False
        for appid in wybrane():
            koniec, apps = apps_w_pliku(linie)   # od nowa: wstawianie przesuwa wiersze
            if koniec is None:
                break
            wpis = apps.get(appid)
            nowe = z_hakiem(wpis[3] if wpis else "")
            if wpis and nowe == wpis[3]:
                continue
            wartosc = nowe.replace("\\", "\\\\").replace('"', '\\"')
            wciecie = linie[koniec][:len(linie[koniec]) - len(linie[koniec].lstrip())] + "\t"
            opcja = f'{wciecie}\t"LaunchOptions"\t\t"{wartosc}"'
            if not wpis:
                linie[koniec:koniec] = [f'{wciecie}"{appid}"', wciecie + "{", opcja, wciecie + "}"]
            elif wpis[2] is not None:
                linie[wpis[2]] = opcja
            else:
                linie.insert(wpis[1], opcja)
            zmiana = True
        if zmiana:
            shutil.copy2(plik, f"{plik}.przed-rejestratorem")
            tmp = Path(f"{plik}.tmp")
            tmp.write_text("\n".join(linie), errors="surrogateescape")
            shutil.copymode(plik, tmp)
            os.replace(tmp, plik)

def wlacz_usluge():
    jednostka = Path.home() / ".config/systemd/user/rejestrator-steam.service"
    if not jednostka.exists():
        jednostka.parent.mkdir(parents=True, exist_ok=True)
        jednostka.write_text("[Unit]\nDescription=Performance recorder: Steam launch options\n\n"
                             f"[Service]\nExecStart=/usr/bin/python3 {DIR}/steam.py czekaj\nRestart=on-failure\n\n"
                             "[Install]\nWantedBy=default.target\n")
        subprocess.run(["systemctl", "--user", "daemon-reload"])
    subprocess.run(["systemctl", "--user", "enable", "--now", "-q", "rejestrator-steam"])

def czekaj():
    while True:
        try:
            if not steam_dziala() and brakujace():
                dopisz()
        except OSError as e:
            print(e, file=sys.stderr, flush=True)
        time.sleep(5)

if __name__ == "__main__" and sys.argv[1:] == ["czekaj"]:
    czekaj()
