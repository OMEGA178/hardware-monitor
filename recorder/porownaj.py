#!/usr/bin/env python3
"""Porownuje dwie sesje gry.
  porownaj            dwie ostatnie
  porownaj -l         lista sesji
  porownaj 1 3        sesje nr 1 i 3 z listy (można podać od 2 do 4)"""
import csv, datetime as dt, glob, json, os, shutil, statistics as st, sys

KAT = os.path.expanduser("~/pomiary")

AKCENT, SZARY, GRUBY, ZIELONY, CZERWONY, ODWR, RESET = (
    ("\033[38;2;100;200;220m", "\033[38;2;135;138;155m", "\033[1m", "\033[38;2;110;220;130m", "\033[38;2;255;95;95m", "\033[7m", "\033[0m")
    if sys.stdout.isatty() else ("",) * 7)

EN = {
    'Zaznacz od 2 do 4 sesji': 'Mark 2 to 4 sessions',
    'Enter – zaznacz,  P – porównaj': 'Enter – mark,  P – compare',
    'PRZECHOWYWANIE NAGRAŃ': 'KEEPING RECORDINGS',
    'Usuwaj po dniach': 'Delete after days',
    'Limit liczby sesji': 'Session limit',
    'Starsze nagrania są kasowane same': 'Older recordings are deleted automatically',
    'Po przekroczeniu limitu znikają najstarsze': 'Over the limit the oldest ones are removed',
    'wyłączone': 'off',
    'Do skasowania teraz (bez możliwości cofnięcia)': 'To be deleted now (cannot be undone)',
    'Nie, zostaw jak jest': 'No, keep as is',
    'Tak, skasuj i zapisz ustawienie': 'Yes, delete and save the setting',
    'KOSZT NAKŁADKI I REJESTRATORA': 'OVERLAY AND RECORDER COST',
    'Rejestrator: CPU [% wątku]': 'Recorder: CPU [% thread]',
    'Rejestrator: RAM [MB]': 'Recorder: RAM [MB]',
    'Zapis klatek [MB/min]': 'Frame log [MB/min]',
    'Ile klatek zabiera nakładka: nie zmierzone (menu → Test kosztu).': 'Overlay FPS impact: not measured (menu → Overlay cost test).',
    'Nakładka: strata klatek zbyt mała, żeby ją zmierzyć.': 'Overlay FPS impact: below what the test can measure.',
    'Koszt nakładki na klatkę': 'Overlay cost per frame',
    'test z': 'tested',
    'W ostatniej z sesji to ok.': 'In the last session about',
    'B względem A, różnice powyżej 2%': 'B against A, differences over 2%',
    'przewiń': 'scroll',
    'wróć': 'back',
    'Test kosztu nakładki': 'Overlay cost test',
    'Ok. 30 s, bez gry: ile czasu zabiera licznik': 'About 30 s, no game: how much time the counter takes',
    'Nakładka w grze: lekka': 'In-game overlay: light',
    'Nakładka w grze: pełna': 'In-game overlay: full',
    'Nakładka w grze: wyłączona': 'In-game overlay: off',
    'Nic nie widać w grze, a klatki i temperatury nadal się nagrywają': 'Nothing on screen in game, frames and temperatures are still recorded',
    'Lekka (klatki na sekundę i temperatury) obciąża mniej; od następnej gry': 'Light (FPS and temperatures) costs less; applies from the next game start',
    'Zamknij najpierw grę, test byłby zafałszowany.': 'Close the game first, the test would be skewed.',
    'Test potrzebuje glxgears i mangohud.': 'The test needs glxgears and mangohud.',
    'Mierzę, ok. 30 s. Pojawi się okienko z kołami zębatymi…': 'Measuring, about 30 s. A window with gears will appear…',
    'Nie udało się odczytać liczby klatek z testu.': 'Could not read FPS from the test.',
    'bez nakładki': 'without overlay',
    'z nakładką': 'with overlay',
    'klatka': 'per frame',
    'WYNIKI': 'RESULTS', 'klatek na sekundę': 'of frames per second', 'klatek/s': 'FPS',
    'A – najstarsza sesja; kolory pokazują różnicę względem A': 'A is the oldest session; colours compare with A',
    'zielony lepiej, czerwony gorzej': 'green is better, red is worse',
    'Każda sesja musi mieć co najmniej 30 s gry.': 'Every session needs at least 30 s of play.',
    'Porównaj zaznaczone': 'Compare ticked', 'Enter – zaznacz od 2 do 4 sesji': 'Enter - tick 2 to 4 sessions',
    '(%command% zostaw bez zmian: Steam wstawia tam grę)': '(leave %command% as it is: Steam puts the game there)',
    'A – wcześniejsza sesja, B – późniejsza': 'A is the earlier session, B the later one',
    '▲▼ wzrost lub spadek: zielony lepiej, czerwony gorzej': '▲▼ up or down: green is better, red is worse',
    'więcej klatek na sekundę i mniej przycięć = lepiej': 'more frames per second and fewer stutters = better',
    'im niżej, tym lepiej': 'lower is better',
    'jak mocno pracował komputer (bez oceny)': 'how hard the computer worked (not rated)',
    'ile zabiera samo nagrywanie: im mniej, tym lepiej': 'what recording itself costs: less is better',
    'AUTOMATYCZNE NAGRYWANIE': 'AUTOMATIC RECORDING', 'Każda gra Steam: włączone': 'Every Steam game: on',
    'Każda gra Steam: wyłączone': 'Every Steam game: off', 'Wybierz gry': 'Choose games',
    'Gry nagrywane automatycznie': 'Games recorded automatically', 'Nie znaleziono gier Steam.': 'No Steam games found.',
    'Enter – zaznacz lub odznacz, Esc – wróć': 'Enter - tick or untick, Esc - back',
    'Działa przy każdym uruchomieniu wybranej gry': 'Applies every time a chosen game starts',
    'Zamknij raz Steam, żeby dokończyć (gry do dopisania: %d)': 'Close Steam once to finish (games to set up: %d)',
    'USTAWIENIA': 'SETTINGS',
    "Temperatury i obciążenie: nagrywane.": "Temperatures and load: recording.", "Klatki w grze: nagrywane.": "Game frames: recording.",
    "Klatki: brak gry z licznikiem. Zaczną się same po uruchomieniu gry.": "Frames: no game with the counter running. They start by themselves when the game starts.",
    "Grę trzeba raz ustawić (pozycja „Ustawienie gry”).": "Each game has to be set up once (\"Game setup\").",
    "Nagrywanie zatrzymane.": "Recording stopped.", "NAGRYWANIE": "RECORDING", "Nagrywaj": "Record", "Zatrzymaj nagrywanie": "Stop recording",
    "Klatki w grze i temperatury komputera naraz": "Game frames and computer temperatures at once", "Ustawienie gry": "Game setup",
    "Raz na grę: linijka do opcji uruchamiania w Steam": "Once per game: the line for Steam launch options",
    'Sesje': 'Sessions',
    'ostatnia': 'latest',
    'wybór': 'select',
    'uruchom': 'run',
    'zamknij': 'close',
    'menu': 'menu',
    'Wybierz sesję A (wcześniejszą)': 'Pick session A (the earlier one)',
    'Wybierz sesję B (porównywaną z A)': 'Pick session B (compared with A)',
    'Porównanie': 'Comparison',
    'PORÓWNANIE': 'COMPARE',
    'POMIAR': 'RECORDING',
    'Dwie ostatnie sesje': 'Last two sessions',
    'Cztery ostatnie sesje': 'Last four sessions',
    'Do czterech nagrań obok siebie': 'Up to four recordings side by side',
    'Wybrane sesje': 'Chosen sessions',
    'Klatki na sekundę, przycięcia i temperatury: co lepsze, co gorsze': 'FPS, stutters and temperatures: what got better or worse',
    'Zaznaczasz od 2 do 4 sesji': 'Tick 2 to 4 sessions',
    'Daty i czas trwania nagrań': 'Dates and length of recordings',
    'Włącz pomiar temperatur': 'Start temperature recording',
    'Bez gry: CPU, GPU, pamięć i ciecz co sekundę': 'No game needed: CPU, GPU, memory and coolant every second',
    'Nagrywanie klatek w grze': 'Recording game frames',
    'Linijka do opcji uruchamiania w Steam': 'The line for Steam launch options',
    'PŁYNNOŚĆ': 'SMOOTHNESS',
    'TEMPERATURY': 'TEMPERATURES',
    'OBCIĄŻENIE': 'LOAD',
    'parametr': 'metric',
    "Czas w grze [min]": "Time in game [min]", "FPS średnio": "Average FPS", "FPS 1% najgorszych": "1% low FPS",
    "FPS 0,1% najgorszych": "0.1% low FPS", "Czas klatki, mediana [ms]": "Median frame time [ms]",
    "Przycinki na minutę": "Stutters per minute", "Temp. CPU [°C]": "CPU temp [°C]", "Temp. GPU [°C]": "GPU temp [°C]",
    "Hotspot GPU [°C]": "GPU hotspot [°C]", "Pamięć GPU [°C]": "GPU memory [°C]", "Ciecz [°C]": "Coolant [°C]",
    "Użycie CPU [%]": "CPU load [%]", "Najb. wątek [%]": "Busiest thread [%]", "Zegar CPU [MHz]": "CPU clock [MHz]",
    "Użycie GPU [%]": "GPU load [%]", "Zegar GPU [MHz]": "GPU clock [MHz]", "Moc GPU [W]": "GPU power [W]",
    "Wentylator GPU [obr.]": "GPU fan [rpm]", "brak": "none", "różnica": "change", "lepiej": "better", "gorzej": "worse",
    "Potrzebne są dwie sesje z co najmniej 30 s gry.": "Two sessions with at least 30 s of play are needed.",
    "Brak sesji.": "No sessions yet.", "Pomiar już trwa.": "Already recording.",
    "Pomiar temperatur uruchomiony.": "Temperature recording started.", "Pomiar nie jest uruchomiony.": "Not recording.",
    "Pomiar zatrzymany.": "Recording stopped.", "Numery dwóch sesji (np. 1 2): ": "Two session numbers (e.g. 1 2): ",
    "Zły numer.": "Wrong number.", "Wklej w Steam: gra → Właściwości → Opcje uruchamiania:": "Paste into Steam: game → Properties → Launch options:",
    "Skopiowane do schowka.": "Copied to clipboard.", "Brak MangoHud: sudo dnf install mangohud": "MangoHud is missing: sudo dnf install mangohud",
    "Porównaj dwie ostatnie sesje": "Compare the last two sessions", "Porównaj wybrane sesje": "Compare chosen sessions",
    "Lista sesji": "List sessions", "Włącz pomiar temperatur teraz": "Start recording temperatures now",
    "Zatrzymaj pomiar": "Stop recording", "Jak nagrywać klatki w grze (opcja Steam)": "How to record game frames (Steam option)",
    "REJESTRATOR WYDAJNOŚCI": "PERFORMANCE RECORDER", "pomiar trwa": "recording", "pomiar wyłączony": "not recording",
    "Wyjście": "Quit", "Enter – menu, Esc lub q – zamknij": "Enter – menu, Esc or q – close",
}

# nazwy pokazywane po polsku; klucze zostają, bo są też w pamięci podręcznej i tłumaczeniu
NAZWY = {
    "Czas w grze [min]": "Czas gry [min]", "FPS średnio": "Klatki/s średnio",
    "FPS 1% najgorszych": "Klatki/s: najsłabsze 1%", "FPS 0,1% najgorszych": "Klatki/s: najsłabsze 0,1%",
    "Czas klatki, mediana [ms]": "Typowy czas klatki [ms]", "Przycinki na minutę": "Przycięcia na minutę",
    "Temp. CPU [°C]": "Procesor [°C]", "Temp. GPU [°C]": "Karta graficzna [°C]",
    "Hotspot GPU [°C]": "Karta: gorący punkt [°C]", "Pamięć GPU [°C]": "Pamięć karty [°C]",
    "Ciecz [°C]": "Ciecz chłodząca [°C]", "Użycie CPU [%]": "Obciążenie procesora [%]",
    "Najb. wątek [%]": "Najbardziej zajęty wątek", "Zegar CPU [MHz]": "Zegar procesora [MHz]",
    "Użycie GPU [%]": "Obciążenie karty [%]", "Zegar GPU [MHz]": "Zegar karty [MHz]",
    "Moc GPU [W]": "Pobór prądu karty [W]", "Wentylator GPU [obr.]": "Wentylator karty [obr.]",
    "VRAM [GB]": "Zajęta pamięć karty [GB]", "RAM [GB]": "Zajęta pamięć RAM [GB]",
    "Rejestrator: CPU [% wątku]": "Rejestrator: procesor [%]", "Rejestrator: RAM [MB]": "Rejestrator: pamięć [MB]",
    "Zapis klatek [MB/min]": "Zapis na dysk [MB/min]",
}
OBJASNIENIA = {"PŁYNNOŚĆ": "więcej klatek na sekundę i mniej przycięć = lepiej", "TEMPERATURY": "im niżej, tym lepiej",
               "OBCIĄŻENIE": "jak mocno pracował komputer (bez oceny)",
               "KOSZT NAKŁADKI I REJESTRATORA": "ile zabiera samo nagrywanie: im mniej, tym lepiej"}

def tr(tekst):
    try:
        en = open(KAT + "/lang").read().strip() != "pl"
    except OSError:
        en = False
    return EN.get(tekst, tekst) if en else NAZWY.get(tekst, tekst)

def data(nazwa):
    return dt.datetime.strptime(nazwa[-23:-4], "%Y-%m-%d_%H-%M-%S")

def komputer():
    w = {}
    for p in glob.glob(KAT + "/komputer_*.csv"):
        dzien = data(p); poprz = dzien
        for r in csv.DictReader(open(p)):
            t = dt.datetime.combine(poprz.date(), dt.time.fromisoformat(r["czas"]))
            if t < poprz - dt.timedelta(hours=12):
                t += dt.timedelta(days=1)
            poprz = t
            w[t] = r
    return w

def klatki_sesji(p):
    """{sekunda: [czasy klatek]}; zwykle split zamiast csv, bo pliki maja po kilkadziesiat MB."""
    with open(p) as f:
        for linia in f:
            h = linia.rstrip().split(",")
            if h[0] == "fps":
                break
        else:
            return {}
        i_ft, i_el = h.index("frametime"), h.index("elapsed")
        start, e0, sek = data(p), None, {}
        for linia in f:
            x = linia.split(",")
            try:
                ft, el = float(x[i_ft]), float(x[i_el])
            except (ValueError, IndexError):
                continue
            if e0 is None:
                e0 = el
            # po uśpieniu lub zminimalizowaniu gry MangoHud zapisuje „klatkę” trwającą nawet godziny
            if ft > 5000:
                continue
            sek.setdefault(int((el - e0) / 1e9), []).append(ft)
    zero = start.replace(microsecond=0)
    return {zero + dt.timedelta(seconds=s): v for s, v in sek.items()}

def sesja(p, komp):
    """Wynik sesji; liczony raz, potem z pamieci podrecznej (~/pomiary/.cache)."""
    klucz = [os.path.getsize(p), os.stat(p).st_mtime_ns,
             sum(os.path.getsize(k) for k in glob.glob(KAT + "/komputer_*.csv")), 3]
    plik = f"{KAT}/.cache/{os.path.basename(p)}.json"
    try:
        with open(plik) as f:
            zapis = json.load(f)
        if zapis["klucz"] == klucz:
            return zapis["wynik"]
    except (OSError, ValueError, KeyError):
        pass
    wynik = policz(p, komp)
    os.makedirs(KAT + "/.cache", exist_ok=True)
    with open(plik, "w") as f:
        json.dump({"klucz": klucz, "wynik": wynik}, f)
    return wynik

def policz(p, komp):
    sek = klatki_sesji(p)
    # sam czas grania: karta mocniej obciazona niz 60% szczytu tej sesji (menu i wczytywanie odpadaja);
    # bez pomiaru komputera liczona jest cala sesja
    moce = sorted(float(komp[t]["gpu_W"] or 0) for t in sek if t in komp)
    if moce:
        prog = 0.6 * moce[int(len(moce) * 0.95)]
        wyb = {t: f for t, f in sek.items() if t in komp and float(komp[t]["gpu_W"] or 0) > prog}
    else:
        wyb = sek
    if len(wyb) < 30:
        return None
    ft = sorted(v for f in wyb.values() for v in f)
    przyc = 0
    for f in wyb.values():
        med = st.median(f)
        przyc += sum(1 for v in f if v > 2 * med and v > med + 8)
    wolne = lambda cz: 1000 / st.mean(ft[-max(1, int(len(ft) * cz)):])
    m = {"Czas w grze [min]": (len(wyb) / 60, 0),
         "FPS średnio": (1000 * len(ft) / sum(ft), 1),
         "FPS 1% najgorszych": (wolne(0.01), 1),
         "FPS 0,1% najgorszych": (wolne(0.001), 1),
         "Czas klatki, mediana [ms]": (st.median(ft), -1),
         "Przycinki na minutę": (przyc / (len(wyb) / 60), -1)}
    for nazwa, pole, znak in (
            ("Temp. CPU [°C]", "cpu_temp_C", -1), ("Temp. GPU [°C]", "gpu_temp_C", -1),
            ("Hotspot GPU [°C]", "gpu_hotspot_C", -1), ("Pamięć GPU [°C]", "gpu_mem_temp_C", -1),
            ("Ciecz [°C]", "ciecz_C", -1), ("Użycie CPU [%]", "cpu_%", 0),
            ("Najb. wątek [%]", "cpu_najbardziej_obciazony_watek_%", 0), ("Zegar CPU [MHz]", "cpu_mhz_max", 0),
            ("Użycie GPU [%]", "gpu_%", 0), ("Zegar GPU [MHz]", "gpu_mhz", 0), ("Moc GPU [W]", "gpu_W", 0),
            ("Wentylator GPU [obr.]", "gpu_wentylator_rpm", 0), ("VRAM [GB]", "vram_GB", 0),
            ("RAM [GB]", "ram_GB", 0),
            ("Rejestrator: CPU [% wątku]", "rejestrator_cpu_%", -1), ("Rejestrator: RAM [MB]", "rejestrator_MB", -1)):
        v = [float(komp[t][pole]) for t in wyb if t in komp and komp[t].get(pole)]
        if v:
            m[nazwa] = (st.mean(v), znak)
    rozmiar = os.path.getsize(p) / 2**20
    m["Zapis klatek [MB/min]"] = (rozmiar / max(1 / 60, (max(sek) - min(sek)).total_seconds() / 60), -1)
    return m

def pliki_sesji():
    return sorted((p for p in glob.glob(KAT + "/*.csv")
                   if not os.path.basename(p).startswith("komputer_") and not p.endswith("summary.csv")), key=data)

# automatyczne usuwanie starych nagrań; 0 = wyłączone
def retencja():
    try:
        with open(KAT + "/retencja.json") as f:
            u = json.load(f)
        return {"dni": int(u.get("dni", 0)), "sesje": int(u.get("sesje", 0))}
    except (OSError, ValueError, TypeError, AttributeError):
        return {"dni": 0, "sesje": 0}

def do_usuniecia(u):
    """Pliki do skasowania przy ustawieniach u. Świeżo zapisywanych (2 min) nie rusza."""
    teraz = dt.datetime.now()
    sesje = pliki_sesji()
    komp = glob.glob(KAT + "/komputer_*.csv")
    stare = set()
    if u["dni"]:
        granica = teraz - dt.timedelta(days=u["dni"])
        stare |= {p for p in sesje + komp if data(p) < granica}
    if u["sesje"] and len(sesje) > u["sesje"]:
        stare |= set(sesje[:-u["sesje"]])
        # temperatury: wszystko, co skończyło się przed najstarszą zostawioną sesją
        prog = data(sesje[-u["sesje"]]).timestamp()
        stare |= {p for p in komp if os.path.getmtime(p) < prog}
    stare |= {p[:-4] + "_summary.csv" for p in stare if os.path.exists(p[:-4] + "_summary.csv")}
    return sorted(p for p in stare if teraz.timestamp() - os.path.getmtime(p) > 120)

def posprzataj():
    for p in do_usuniecia(retencja()):
        for plik in (p, f"{KAT}/.cache/{os.path.basename(p)}.json"):
            try:
                os.remove(plik)
            except FileNotFoundError:
                pass

def opis(p):
    """np. 30.12 20:55 · World of Tanks · 15 min"""
    gra = os.path.basename(p)[:-24]
    if len(gra) > 22:
        gra = gra[:21] + "…"
    try:
        with open(p, "rb") as f:
            f.seek(-600, os.SEEK_END)
            koniec = os.path.getmtime(p) - data(p).timestamp()
        minuty = f"  ·  {max(1, round(koniec / 60))} min"
    except OSError:
        minuty = ""
    return f"{data(p):%d.%m %H:%M}  ·  {gra}{minuty}"

def lista(margines=""):
    for n, p in enumerate(pliki_sesji(), 1):
        print(f"{margines}{SZARY}{n:3}{RESET}  {opis(p)}")
    if not pliki_sesji():
        print(margines + tr("Brak sesji."))

SEKCJE = {"Czas w grze [min]": "PŁYNNOŚĆ", "Temp. CPU [°C]": "TEMPERATURY", "Użycie CPU [%]": "OBCIĄŻENIE",
          "Rejestrator: CPU [% wątku]": "KOSZT NAKŁADKI I REJESTRATORA", "Zapis klatek [MB/min]": "KOSZT NAKŁADKI I REJESTRATORA"}

def koszt_nakladki(fps_klatka_ms):
    """Wynik testu z menu („Test kosztu nakładki”)."""
    try:
        with open(KAT + "/koszt.json") as f:
            k = json.load(f)
    except (OSError, ValueError):
        return [tr("Ile klatek zabiera nakładka: nie zmierzone (menu → Test kosztu).")]
    if k["ms"] <= 0:
        return [tr("Nakładka: strata klatek zbyt mała, żeby ją zmierzyć.")]
    return [f"{tr('Koszt nakładki na klatkę')}: {k['ms']:.3f} ms  ({tr('test z')} {k['kiedy']})",
            f"{tr('W ostatniej z sesji to ok.')} {100 * k['ms'] / fps_klatka_ms:.1f}% {tr('klatek na sekundę')}"]

def tabela_wielu(para, szer, pisz):
    """3 lub 4 sesje obok siebie; kolor liczby to porównanie z A."""
    litery = "ABCD"[:len(para)]
    nazwa = max(14, szer - 1 - 9 * len(para))
    kreska = f"{SZARY}{'─' * (szer - 1)}{RESET}"
    for litera, (p, _) in zip(litery, para):
        pisz(f"{AKCENT}{litera}{RESET}  {opis(p)}")
    pisz(f"{SZARY}{tr('A – najstarsza sesja; kolory pokazują różnicę względem A')}{RESET}")
    pisz(f"{SZARY}{tr('zielony lepiej, czerwony gorzej')}{RESET}")
    pisz()
    pisz(f"{SZARY}{tr('parametr'):{nazwa}}" + "".join(f"{l:>9}" for l in litery) + RESET)
    pisz(kreska)
    wyniki = [s for _, s in para]
    sekcja = None
    for n in dict.fromkeys(k for s in wyniki for k in s):
        if n in SEKCJE and SEKCJE[n] != sekcja:
            sekcja = SEKCJE[n]
            pisz(f"{AKCENT}{GRUBY}{tr(sekcja)}{RESET}")
            pisz(f"{SZARY}{tr(OBJASNIENIA[sekcja])}{RESET}")
        wiersz = f"{tr(n)[:nazwa - 1]:{nazwa}}"
        baza, znak = wyniki[0].get(n) or (None, 0)
        for i, s in enumerate(wyniki):
            if n not in s:
                wiersz += f"{tr('brak'):>9}"
                continue
            v, kolor = s[n][0], ""
            if i and znak and baza is not None and abs(v - baza) >= 0.05 and abs(v - baza) > 0.02 * abs(baza):
                kolor = ZIELONY if (v - baza) * znak > 0 else CZERWONY
            wiersz += f"{kolor}{v:9.1f}{RESET if kolor else ''}"
        pisz(wiersz)
    pisz(kreska)
    for linia in koszt_nakladki(wyniki[-1]["Czas klatki, mediana [ms]"][0]):
        pisz(SZARY + linia + RESET)

def porownaj(numery=None, margines="", szer=None, ile=2):
    szer = min(64, szer or shutil.get_terminal_size().columns - 2)
    pliki, komp = pliki_sesji(), None
    komp = komputer()
    para = []
    if numery:
        para = [(p, sesja(p, komp)) for p in (pliki[n - 1] for n in numery)]
    else:
        for p in reversed(pliki):
            s = sesja(p, komp)
            if s:
                para.insert(0, (p, s))
            if len(para) == ile:
                break
    pisz = lambda tekst="": print(margines + tekst)
    if len(para) < 2 or not all(s for _, s in para):
        return pisz(tr("Każda sesja musi mieć co najmniej 30 s gry." if numery else "Potrzebne są dwie sesje z co najmniej 30 s gry."))
    if len(para) > 2:
        return tabela_wielu(para, szer, pisz)
    (pa, a), (pb, b) = para
    procent = szer >= 60
    nazwa = max(14, szer - (37 if procent else 31))
    kreska = f"{SZARY}{'─' * (szer - 1)}{RESET}"
    pisz(f"{AKCENT}A{RESET}  {opis(pa)}")
    pisz(f"{AKCENT}B{RESET}  {opis(pb)}")
    pisz(f"{SZARY}{tr('A – wcześniejsza sesja, B – późniejsza')}{RESET}")
    pisz(f"{SZARY}{tr('▲▼ wzrost lub spadek: zielony lepiej, czerwony gorzej')}{RESET}")
    pisz()
    pisz(f"{SZARY}{tr('parametr'):{nazwa}}{'A':>8}{'B':>8}{tr('różnica'):>9}{'%' if procent else '':>7}{RESET}")
    pisz(kreska)
    sekcja = None
    for n in dict.fromkeys([*a, *b]):
        if n in SEKCJE and SEKCJE[n] != sekcja:
            sekcja = SEKCJE[n]
            pisz(f"{AKCENT}{GRUBY}{tr(sekcja)}{RESET}")
            pisz(f"{SZARY}{tr(OBJASNIENIA[sekcja])}{RESET}")
        etykieta = tr(n)[:nazwa - 1]
        x, znak = a.get(n) or (None, b[n][1])
        y = b[n][0] if n in b else None
        if x is None or y is None:
            pisz(f"{etykieta:{nazwa}}{tr('brak') if x is None else format(x, '.1f'):>8}{tr('brak') if y is None else format(y, '.1f'):>8}")
            continue
        d = y - x
        ocena = ""
        if znak and abs(d) >= 0.05 and abs(d) > 0.02 * abs(x):
            dobrze = d * znak > 0
            ocena = f"{ZIELONY if dobrze else CZERWONY}{'▲' if d > 0 else '▼'}{RESET}"
        # od 1000% czytelniejsza jest krotność
        proc = ("-" if not x else f"×{y / x:.0f}" if abs(d / x) >= 10 else f"{100 * d / x:+.0f}%") if procent else ""
        pisz(f"{etykieta:{nazwa}}{x:8.1f}{y:8.1f}{d:+9.1f}{proc:>7} {ocena}")
    for linia in koszt_nakladki(b["Czas klatki, mediana [ms]"][0]):
        pisz(SZARY + linia + RESET)

def main():
    if "--sprzataj" in sys.argv:
        posprzataj()
    elif "-l" in sys.argv:
        lista()
    else:
        porownaj(tuple(int(a) for a in sys.argv[1:5]) if len(sys.argv) > 2 else None)

if __name__ == "__main__":
    main()
