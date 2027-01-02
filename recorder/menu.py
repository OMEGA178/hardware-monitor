#!/usr/bin/env python3
"""Menu rejestratora wydajnosci / performance recorder menu."""
import contextlib, io, json, os, re, select, shutil, subprocess, sys, tempfile, termios, time, tty
from pathlib import Path

import porownaj
import steam
from porownaj import tr, AKCENT, SZARY, GRUBY, ZIELONY, CZERWONY, ODWR, RESET

DIR = Path(__file__).resolve().parent
ZAMKNIJ = ("q", "Q", "\x1b")

def rozmiar():
    return shutil.get_terminal_size()

def klawisz():
    """Jeden klawisz bez Entera; "resize", gdy zmienil sie rozmiar okna."""
    if not sys.stdin.isatty():
        return sys.stdin.readline()[:1] or "q"
    stare, byl = termios.tcgetattr(0), rozmiar()
    try:
        tty.setcbreak(0)
        while not select.select([0], [], [], 0.2)[0]:
            if rozmiar() != byl:
                return "resize"
        return os.read(0, 1024).decode(errors="ignore")
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, stare)

def szerokosc():
    return max(40, min(66, rozmiar().columns - 4))

def margines():
    return " " * max(0, (rozmiar().columns - szerokosc()) // 2)

def pisz(tekst=""):
    m = margines()
    print("\n".join(m + l for l in tekst.split("\n")))

def aktywny():
    return subprocess.run(["systemctl", "--user", "is-active", "-q", "pomiary"]).returncode == 0

def naglowek(podtytul):
    print("\033[2J\033[H", end="")
    trwa = aktywny()
    tytul = tr("REJESTRATOR WYDAJNOŚCI")
    stan = "● " + tr("pomiar trwa") if trwa else "○ " + tr("pomiar wyłączony")
    srodek = szerokosc() - 2
    pisz()
    pisz(f"{AKCENT}╭{'─' * srodek}╮{RESET}")
    pisz(f"{AKCENT}│{RESET}  {GRUBY}{tytul}{RESET}{' ' * (srodek - 4 - len(tytul) - len(stan))}"
         f"{ZIELONY if trwa else SZARY}{stan}{RESET}  {AKCENT}│{RESET}")
    pisz(f"{AKCENT}│{RESET}  {SZARY}{podtytul[:srodek - 2]:<{srodek - 2}}{RESET}{AKCENT}│{RESET}")
    pisz(f"{AKCENT}╰{'─' * srodek}╯{RESET}")

def podsumowanie():
    pliki = porownaj.pliki_sesji()
    if not pliki:
        return tr("Brak sesji.")
    return f"{tr('Sesje')}: {len(pliki)}  ·  {tr('ostatnia')}: {porownaj.data(pliki[-1]):%d.%m %H:%M}"

def wybierz(podtytul, pozycje, start=0, glowne=False, skroty={}):
    """pozycje: (naglowek sekcji lub None, nazwa, opis). Zwraca numer albo None."""
    i = start
    while True:
        naglowek(podtytul)
        for n, (sekcja, nazwa, opis) in enumerate(pozycje):
            if sekcja:
                pisz(f"\n  {AKCENT}{GRUBY}{sekcja}{RESET}")
            numer = str(n + 1) if n < 9 else " "
            if n == i:
                pisz(f"  {ODWR}{AKCENT} {numer}  {nazwa[:szerokosc() - 9]:<{szerokosc() - 9}}{RESET}")
                if opis:
                    pisz(f"       {SZARY}{opis[:szerokosc() - 8]}{RESET}")
            else:
                pisz(f"   {SZARY}{numer}{RESET}  {nazwa}")
        klawisze = f"Esc / q {tr('zamknij')}" if glowne else f"Esc {tr('wróć')}   q {tr('zamknij')}"
        pisz(f"\n  {SZARY}↑↓ {tr('wybór')}   Enter {tr('uruchom')}   {klawisze}{RESET}")
        sys.stdout.flush()
        k = klawisz()
        if k == "resize":
            continue
        if k == "\x1b":
            return None
        if k in ZAMKNIJ:
            sys.exit(0)
        if k.lower() in skroty:
            return skroty[k.lower()]
        if k in ("\x1b[A", "k"):
            i = (i - 1) % len(pozycje)
        elif k in ("\x1b[B", "j"):
            i = (i + 1) % len(pozycje)
        elif k in ("\n", "\r", " "):
            return i
        elif k.isdigit() and 0 < int(k) <= len(pozycje):
            return int(k) - 1

def pokaz(podtytul, funkcja):
    """Wynik pod naglowkiem; przewijany i przerysowywany po zmianie rozmiaru okna."""
    od, szer, linie = 0, None, []
    while True:
        if szer != szerokosc():
            # funkcje z efektami ubocznymi (start/stop) wykonuja sie tylko raz
            if szer is None or funkcja.__name__ == "<lambda>":
                bufor = io.StringIO()
                with contextlib.redirect_stdout(bufor):
                    funkcja()
                linie = bufor.getvalue().rstrip("\n").split("\n")
            szer = szerokosc()
        naglowek(podtytul)
        miejsce = max(3, rozmiar().lines - 10)
        od = max(0, min(od, len(linie) - miejsce))
        pisz()
        for l in linie[od:od + miejsce]:
            print(margines() + l.strip("\r") if not l.startswith(margines()) else l)
        przewijanie = f"↑↓ {tr('przewiń')} ({od + 1}–{min(len(linie), od + miejsce)}/{len(linie)})   " if len(linie) > miejsce else ""
        pisz(f"\n {SZARY}{przewijanie}Esc / Enter {tr('wróć')}   q {tr('zamknij')}{RESET}")
        sys.stdout.flush()
        k = klawisz()
        if k in ("\x1b", "\n", "\r"):
            return
        if k in ZAMKNIJ:
            sys.exit(0)
        # kółko myszy przysyła po kilka strzałek naraz
        ruchy = {"\x1b[A": -1, "k": -1, "\x1b[B": 1, "j": 1, "\x1b[5~": -miejsce, "\x1b[6~": miejsce, " ": miejsce}
        od += sum(ruchy.get(z, 0) for z in re.findall(r"\x1b\[[0-9]*[A-Z~]|.", k))

def gra_z_mangohud():
    """Czy dziala gra z zaladowanym MangoHud (tylko wtedy da sie liczyc klatki)."""
    for mapy in Path("/proc").glob("[0-9]*/maps"):
        try:
            if "libMangoHud" in mapy.read_text(errors="ignore"):
                return True
        except OSError:
            pass
    return False

def klatki(wlacz):
    if shutil.which("mangohudctl"):
        subprocess.run(["mangohudctl", "set", "log_session", "1" if wlacz else "0"], capture_output=True)

def start():
    if not aktywny():
        r = subprocess.run(["systemd-run", "--user", "--unit=pomiary", "--collect", sys.executable, str(DIR / "rejestruj.py")],
                           capture_output=True, text=True)
        if r.returncode:
            return pisz(r.stderr)
    pisz(f"{ZIELONY}✓{RESET} " + tr("Temperatury i obciążenie: nagrywane."))
    if gra_z_mangohud():
        klatki(True)
        pisz(f"{ZIELONY}✓{RESET} " + tr("Klatki w grze: nagrywane."))
    else:
        pisz(f"{CZERWONY}!{RESET} " + tr("Klatki: brak gry z licznikiem. Zaczną się same po uruchomieniu gry."))
        pisz("  " + tr("Grę trzeba raz ustawić (pozycja „Ustawienie gry”)."))

def stop():
    if gra_z_mangohud():
        klatki(False)
    if aktywny():
        subprocess.run(["systemctl", "--user", "stop", "pomiary"])
    pisz(f"{ZIELONY}✓{RESET} " + tr("Nagrywanie zatrzymane."))

def wybrane():
    pliki = porownaj.pliki_sesji()[::-1][:9]
    if len(pliki) < 2:
        return pokaz(tr("Porównaj wybrane sesje"), lambda: pisz(tr("Potrzebne są dwie sesje z co najmniej 30 s gry.")))
    zaznaczone, i = set(), 1
    while True:
        # przycisk na górze, żeby zawsze było go widać
        pozycje = [(None, f"▶ {tr('Porównaj zaznaczone')} ({len(zaznaczone)}/4)", tr("Zaznacz od 2 do 4 sesji"))]
        pozycje += [(None, ("[x] " if p in zaznaczone else "[ ] ") + porownaj.opis(p), "") for p in pliki]
        w = wybierz(tr("Enter – zaznacz,  P – porównaj"), pozycje, i, skroty={"p": 0})
        if w is None:
            return
        if w:
            i = w
            p = pliki[w - 1]
            if p in zaznaczone:
                zaznaczone.remove(p)
            elif len(zaznaczone) < 4:
                zaznaczone.add(p)
        elif len(zaznaczone) >= 2:
            wszystkie = porownaj.pliki_sesji()
            numery = tuple(sorted(wszystkie.index(p) + 1 for p in zaznaczone))  # od najstarszej
            pokaz(tr("Porównanie"), lambda: porownaj.porownaj(numery, szer=szerokosc()))

def opcja_steam():
    linia = f"{DIR}/klatki.sh %command%"
    pisz(tr("Wklej w Steam: gra → Właściwości → Opcje uruchamiania:") + f"\n\n  {AKCENT}{linia}{RESET}")
    pisz(f"{SZARY}{tr('(%command% zostaw bez zmian: Steam wstawia tam grę)')}{RESET}")
    if shutil.which("wl-copy"):
        # wl-copy zostaje w tle; bez odcięcia od terminala okno menu nie chce się zamknąć
        subprocess.run(["wl-copy", linia], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pisz(f"\n{ZIELONY}✓{RESET} " + tr("Skopiowane do schowka."))
    if not shutil.which("mangohud"):
        pisz(f"\n{CZERWONY}!{RESET} " + tr("Brak MangoHud: sudo dnf install mangohud"))

def przelacz_wszystkie():
    u = steam.ustawienia()
    u["wszystkie"] = not u["wszystkie"]
    steam.zapisz(u)

def wybor_gier():
    i = 0
    while True:
        u, gry = steam.ustawienia(), steam.gry()
        if not gry:
            return pokaz(tr("Gry nagrywane automatycznie"), lambda: pisz(tr("Nie znaleziono gier Steam.")))
        pozycje = [(None, ("[x] " if u["wszystkie"] or g in u["gry"] else "[ ] ") + n, "") for g, n in gry.items()]
        w = wybierz(tr("Enter – zaznacz lub odznacz, Esc – wróć"), pozycje, i)
        if w is None:
            return
        i, appid = w, list(gry)[w]
        # odznaczenie przy „wszystkich” zamienia je na listę pozostałych
        zaznaczone = set(gry) if u["wszystkie"] else set(u["gry"])
        steam.zapisz({"wszystkie": False, "gry": sorted(zaznaczone ^ {appid})})

def stan_auto():
    try:
        czeka = steam.brakujace()
    except OSError:
        return ""
    if not czeka:
        return "Działa przy każdym uruchomieniu wybranej gry"
    return "Zamknij raz Steam, żeby dokończyć (gry do dopisania: %d)"

def opis_auto():
    o = stan_auto()
    return tr(o) % len(steam.brakujace()) if "%d" in o else tr(o)

def ustaw_retencje(klucz, nazwa, wartosci):
    u = porownaj.retencja()
    pozycje = [(None, tr("wyłączone") if not v else str(v), "") for v in wartosci]
    w = wybierz(tr(nazwa), pozycje, wartosci.index(u[klucz]) if u[klucz] in wartosci else 0)
    if w is None:
        return
    nowe = dict(u, **{klucz: wartosci[w]})
    pliki = porownaj.do_usuniecia(nowe)
    if pliki:
        mb = sum(os.path.getsize(p) for p in pliki) / 1e6
        pytanie = f"{tr('Do skasowania teraz (bez możliwości cofnięcia)')}: {len(pliki)} CSV, {mb:.0f} MB"
        if wybierz(pytanie, [(None, tr("Nie, zostaw jak jest"), pytanie), (None, tr("Tak, skasuj i zapisz ustawienie"), pytanie)]) != 1:
            return
    (DIR / "retencja.json").write_text(json.dumps(nowe))
    porownaj.posprzataj()

def tryb_nakladki():
    if (DIR / "bez-nakladki").exists():
        return "wyłączona"
    return "pełna" if (DIR / "pelna-nakladka").exists() else "lekka"

def nakladka():
    """Kolejno: lekka → pełna → wyłączona."""
    tryb = tryb_nakladki()
    (DIR / "pelna-nakladka").unlink(missing_ok=True)
    (DIR / "bez-nakladki").unlink(missing_ok=True)
    if tryb == "lekka":
        (DIR / "pelna-nakladka").touch()
    elif tryb == "pełna":
        (DIR / "bez-nakladki").touch()

def fps_testu(przedrostek, env):
    """Sredni FPS glxgears przez ok. 15 s (pierwszy odczyt odrzucany)."""
    try:
        wynik = subprocess.run(przedrostek + ["glxgears"], env=env, capture_output=True, text=True, timeout=16).stdout
    except subprocess.TimeoutExpired as e:
        wynik = e.stdout or ""
        wynik = wynik.decode() if isinstance(wynik, bytes) else wynik
    fps = [float(x) for x in re.findall(r"= ([0-9.]+) FPS", wynik)]
    return sum(fps[1:]) / len(fps[1:]) if len(fps) > 1 else None

def test_kosztu():
    if gra_z_mangohud():
        return pisz(tr("Zamknij najpierw grę, test byłby zafałszowany."))
    if not (shutil.which("glxgears") and shutil.which("mangohud")):
        return pisz(tr("Test potrzebuje glxgears i mangohud."))
    pisz(tr("Mierzę, ok. 30 s. Pojawi się okienko z kołami zębatymi…"))
    sys.stdout.flush()
    env = dict(os.environ, vblank_mode="0", __GL_SYNC_TO_VBLANK="0")
    bez = fps_testu(["stdbuf", "-oL"], env)
    with tempfile.TemporaryDirectory() as tmp:
        konfig = "fps,cpu_temp,gpu_temp,frame_timing=0"
        if tryb_nakladki() == "pełna":
            konfig = "read_cfg"
        elif tryb_nakladki() == "wyłączona":
            konfig = "fps,alpha=0,background_alpha=0,text_outline=0,frame_timing=0"
        env["MANGOHUD_CONFIG"] = f"{konfig},autostart_log=1,log_duration=0,log_interval=0,output_folder={tmp}"
        z = fps_testu(["mangohud", "stdbuf", "-oL"], env)
    if not bez or not z:
        return pisz(tr("Nie udało się odczytać liczby klatek z testu."))
    ms = round(1000 / z - 1000 / bez, 4)
    (DIR / "koszt.json").write_text(json.dumps({"ms": ms, "kiedy": time.strftime("%d.%m %H:%M")}))
    pisz(f"\n{tr('bez nakładki')}: {bez:.0f} {tr('klatek/s')}\n{tr('z nakładką')}: {z:.0f} {tr('klatek/s')}\n"
         f"{tr('Koszt nakładki na klatkę')}: {max(0, ms):.3f} ms")

def porownanie():
    pokaz(tr("Porównanie"), lambda: porownaj.porownaj(szer=szerokosc()))

def menu():
    # przyciski na widzecie
    if sys.argv[1:2] in (["start"], ["stop"]):
        return start() if sys.argv[1] == "start" else stop()
    if sys.argv[1:2] == ["compare"]:
        porownanie()
    porownaj.posprzataj()
    i = 0
    while True:
        tryb = tryb_nakladki()
        akcje = [("NAGRYWANIE", "Zatrzymaj nagrywanie" if aktywny() else "Nagrywaj", "Klatki w grze i temperatury komputera naraz",
                  lambda: pokaz(tr("NAGRYWANIE"), stop if aktywny() else start)),
                 ("WYNIKI", "Dwie ostatnie sesje", "Klatki na sekundę, przycięcia i temperatury: co lepsze, co gorsze", porownanie),
                 (None, "Cztery ostatnie sesje", "Do czterech nagrań obok siebie",
                  lambda: pokaz(tr("Porównanie"), lambda: porownaj.porownaj(szer=szerokosc(), ile=4))),
                 (None, "Wybrane sesje", "Zaznaczasz od 2 do 4 sesji", wybrane),
                 (None, "Lista sesji", "Daty i czas trwania nagrań", lambda: pokaz(tr("Lista sesji"), lambda: porownaj.lista())),
                 ("USTAWIENIA", "Ustawienie gry", "Raz na grę: linijka do opcji uruchamiania w Steam", lambda: pokaz("Steam", opcja_steam)),
                 (None, "Nakładka w grze: " + tryb,
                  "Nic nie widać w grze, a klatki i temperatury nadal się nagrywają" if tryb == "wyłączona"
                  else "Lekka (klatki na sekundę i temperatury) obciąża mniej; od następnej gry", nakladka),
                 (None, "Test kosztu nakładki", "Ok. 30 s, bez gry: ile czasu zabiera licznik", lambda: pokaz(tr("Test kosztu nakładki"), test_kosztu))]
        wszystkie = steam.ustawienia()["wszystkie"]
        opis = opis_auto()
        akcje[5:5] = [("AUTOMATYCZNE NAGRYWANIE", "Każda gra Steam: " + ("włączone" if wszystkie else "wyłączone"), opis, przelacz_wszystkie),
                      (None, "Wybierz gry", opis, wybor_gier)]
        u = porownaj.retencja()
        akcje += [("PRZECHOWYWANIE NAGRAŃ", tr("Usuwaj po dniach") + ": " + str(u["dni"] or tr("wyłączone")),
                   "Starsze nagrania są kasowane same",
                   lambda: ustaw_retencje("dni", "Usuwaj po dniach", [0, 7, 14, 30, 60, 90])),
                  (None, tr("Limit liczby sesji") + ": " + str(u["sesje"] or tr("wyłączone")),
                   "Po przekroczeniu limitu znikają najstarsze",
                   lambda: ustaw_retencje("sesje", "Limit liczby sesji", [0, 5, 10, 20, 50]))]
        w = wybierz(podsumowanie(), [(tr(s) if s else None, tr(n), tr(o) if o else "") for s, n, o, _ in akcje], i, glowne=True)
        if w is None:
            return
        i = w
        akcje[w][3]()

def main():
    # osobny ekran (jak w less/htop): po wyjsciu terminal wraca do poprzedniego stanu, bez resztek menu
    ekran = sys.stdout.isatty() and sys.argv[1:2] not in (["start"], ["stop"])
    if ekran:
        print("\033[?1049h\033[?25l", end="", flush=True)
    try:
        menu()
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        if ekran:
            print("\033[?25h\033[?1049l", end="", flush=True)

if __name__ == "__main__":
    main()
