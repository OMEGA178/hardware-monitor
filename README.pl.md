[English](README.md) · **Polski**

# Monitor sprzętu

Widżet pulpitu dla [end4-pC](https://github.com/pctrade/end4-pC) z opcjonalnym rejestratorem wydajności w grach.

![Monitor sprzętu](docs/monitor-pl.gif)

*Obciążenie, temperatury, sieć, dyski, partycje i procesy w animacji to dane przykładowe.*

- [Widżet](#widżet)
- [Instalacja](#instalacja)
- [Rejestrator wydajności](#rejestrator-wydajności-opcjonalny)
- [Wymagania](#wymagania)
- [Na czym testuję](#na-czym-testuję)

## Widżet
| Sekcja | Co pokazuje |
|---|---|
| Wskaźniki | procesor, karta graficzna, RAM, VRAM i dysk systemowy, z temperaturami, zegarami i mocą |
| Wykresy | obciążenie, temperatury, transfer sieci i dysków |
| Wątki procesora | obciążenie i zegar każdego wątku |
| Procesy i partycje | co najbardziej zajmuje procesor i RAM, miejsce na zamontowanych partycjach |
| Karta graficzna | hotspot i temperatura pamięci, limit mocy, napięcie, wentylator, łącze PCIe |
| Chłodzenie i czujniki | obroty wentylatorów i pompy, temperatury dysków, RAM i płyty |
| Komputer | płyta główna, BIOS, średnie obciążenie, pakiety, łącze sieciowe, dyski |

- Wskaźniki animują się w 24 Hz, odczyty przychodzą 2 razy na sekundę.
- Słupki wątków pokazują procent, a ich wysokość ma skalę pierwiastkową, żeby małe obciążenia były widoczne.
- Widżet nie odczytuje i nie pokazuje adresu IP.
- Rozmiar dopasowuje się do ekranu: 100% przy wysokości 1440 px, 75% przy 1080p, 150% przy 4K.

## Instalacja
```sh
git clone https://github.com/OMEGA178/hardware-monitor
cd hardware-monitor
./install.sh pl      # albo: ./install.sh en
```
Zrestartuj powłokę (Ctrl+Super+R), dodaj widżet zasobów, najedź na niego i wybierz **Widżet zaawansowany**.

Instalator pyta, czy dodać rejestrator. Bez zgody instaluje się sam widżet. Sam rejestrator: `./recorder/install.sh pl`.

## Rejestrator wydajności (opcjonalny)
Zapisuje klatki w grze (MangoHud) razem z temperaturami i obciążeniem komputera, a potem porównuje sesje. Po instalacji na widżecie są przyciski **Nagrywaj**, **Porównaj** i **Menu**.

![Menu rejestratora](docs/menu-pl.png)

*Funkcje są stale dodawane, więc wygląd menu może się różnić od zrzutów ekranu.*

### Wyniki
Średni FPS, 1% i 0,1% najgorszych, mediana czasu klatki, przycinki na minutę, temperatury, zegary, moc, pamięć i koszt samego rejestratora. Zielony znaczy lepiej, czerwony gorzej (różnice powyżej 2%). Każda sekcja ma krótkie objaśnienie. Esc cofa o krok, q zamyka menu. „Klatki” dłuższe niż 5 s (uśpiona lub zminimalizowana gra) są pomijane.

![Porównanie dwóch sesji](docs/results-pl.png)

*Dane przykładowe.*

Porównasz dwie ostatnie sesje albo zaznaczysz własne, **od 2 do 4**. Przy trzech i czterech stoją obok siebie, a kolory porównują każdą z najstarszą.

![Porównanie czterech sesji](docs/compare4-pl.png)

*Dane przykładowe.*

**Cztery ostatnie sesje** porównuje do czterech najnowszych nagrań. W **Wybranych sesjach** Enter zaznacza sesję, a P porównuje.

### Przechowywanie nagrań
Menu może kasować nagrania starsze niż 7–90 dni albo zostawiać tylko 5–50 najnowszych sesji. Obie opcje są domyślnie wyłączone. Jeśli ustawienie skasowałoby istniejące pliki, menu najpierw pyta; skasowanych plików nie da się odzyskać. Czyszczenie działa po grze i przy otwarciu menu.

### Automatyczne nagrywanie
- **Każda gra Steam**: jeden przełącznik w menu.
- **Wybierz gry**: zaznaczasz gry na liście zainstalowanych.

![Wybór gier](docs/games-pl.png)

*Przykładowe nazwy gier.*

Nagrywanie zaczyna się i kończy razem z grą. Mała usługa użytkownika (`rejestrator-steam`) dopisuje `klatki.sh` do opcji uruchamiania wybranych gier w Steam i zachowuje pozostałe opcje. Działający Steam nadpisuje ten plik, więc po zaznaczeniu nowych gier **zamknij raz Steam**. Wyłączenie usługi: `systemctl --user disable --now rejestrator-steam`.

### Ustawienie ręczne (bez listy)
1. Wklej w Steam (Właściwości → Opcje uruchamiania) linijkę z menu („Ustawienie gry”): `/home/UŻYTKOWNIK/pomiary/klatki.sh %command%`.
2. Graj. Pliki trafiają do `~/pomiary`.
3. Po drugiej sesji porównaj je z menu albo komendą `porownaj` (`~/.local/bin`).

### Nakładka w grze
| Tryb | Co widać |
|---|---|
| lekka (domyślnie) | FPS i temperatury |
| pełna | twoja konfiguracja MangoHud |
| wyłączona | nic; klatki i temperatury nadal się nagrywają |

Prawy Shift + F12 ukrywa ją i pokazuje. Zmiana działa od następnego uruchomienia gry. Nakładki nie sprawdzałem w grach z anty-cheatem; zaznaczasz je na własne ryzyko.

Test kosztu nakładki używa `glxgears`, więc jego wynik to przybliżenie.

## Wymagania
- Widżet: Linux z end4-pC, procesor i karta AMD; widżet skaluje się z ekranem. Temperatura procesora Intel też jest odczytywana; odczyty kart NVIDIA nie działają. Liczba pakietów wymaga `rpm`.
- Rejestrator: MangoHud, Python 3, karta AMD, terminal (kitty, foot, alacritty lub konsole); do testu kosztu `glxgears`. Instalator dopisuje do `~/.config/hypr/custom/rules.lua` regułę okna menu (kopia: `rules.lua.before-recorder`).

## Na czym testuję
- Fedora 45, Hyprland 0.57.2, quickshell-git 0.3.2, [end4-pC](https://github.com/pctrade/end4-pC)
- AMD Ryzen 7 9800X3D, Radeon RX 7900 XT/XTX, ASUS ROG STRIX X870-A GAMING WIFI
- Ekran 3440x1440

## Licencja
GPL-3.0, jak end4-pC.
