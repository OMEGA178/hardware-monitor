[English](README.md) · **Polski**

# Monitor sprzętu

Widżet pulpitu dla [end4-pC](https://github.com/pctrade/end4-pC): procesor, karta graficzna, RAM, dyski, sieć, obciążenie każdego wątku, wentylatory i temperatury.

Wskaźniki animują się w 24 Hz, odczyty przychodzą 2 razy na sekundę. Słupki wątków procesora pokazują procent, a ich wysokość ma skalę pierwiastkową, żeby małe obciążenia były widoczne.

![Monitor sprzętu](docs/monitor-pl.png)

*Sieć, partycje i procesy na zrzucie to dane przykładowe.*

## Instalacja
```sh
./install.sh pl
```
Zrestartuj powłokę (Ctrl+Super+R), dodaj widżet zasobów, najedź na niego i wybierz **Widżet zaawansowany**.

## Rejestrator wydajności (opcjonalny)
Zapisuje klatki w grze (MangoHud) razem z temperaturami i obciążeniem komputera, a potem porównuje sesje: FPS, 1% i 0,1% najgorszych, przycinki na minutę, temperatury i koszt samej nakładki. Instalator pyta, czy go zainstalować; bez zgody instaluje się sam widżet.

| ![Menu](docs/menu-pl.png) |
|---|

Na widżecie pojawiają się wtedy przyciski **Nagrywaj**, **Porównaj** i **Menu**.

1. Raz dla każdej gry wklej w Steam (Właściwości → Opcje uruchamiania) linijkę z menu („Ustawienie gry”): `/home/UŻYTKOWNIK/pomiary/klatki.sh %command%`.
2. Graj. Nagrywanie rusza samo, pliki trafiają do `~/pomiary`.
3. Po drugiej sesji porównaj je z menu albo komendą `porownaj` (`~/.local/bin`).

Nakładka w grze jest domyślnie lekka (FPS i temperatury); pełną, z twojej konfiguracji MangoHud, włączysz w menu. Test kosztu nakładki używa `glxgears`, więc jego wynik to przybliżenie.

Wymaga: MangoHud, Python 3, karta AMD, terminal (kitty, foot, alacritty lub konsole); do testu kosztu `glxgears`. Instalator dopisuje do `~/.config/hypr/custom/rules.lua` regułę okna menu (kopia: `rules.lua.before-recorder`). Sam rejestrator można zainstalować przez `./recorder/install.sh pl`.

## Najlepiej działa na
Linuksie z end4-pC, z procesorem i kartą AMD oraz szerokim ekranem (widżet ma 1080 px szerokości). Temperatura procesora Intel też jest odczytywana; odczyty kart NVIDIA nie działają. Liczba pakietów wymaga `rpm`.

## Na czym testuję
- Fedora 45, Hyprland 0.57.2, quickshell-git 0.3.2, [end4-pC](https://github.com/pctrade/end4-pC)
- AMD Ryzen 7 9800X3D, Radeon RX 7900 XT/XTX, ASUS ROG STRIX X870-A GAMING WIFI
- Ekran 3440x1440

## Licencja
GPL-3.0, jak end4-pC.
