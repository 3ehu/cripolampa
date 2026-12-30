# Tutorial: jak zbudować lampki Cripolampa

[English version](README.md)

![Obie lampki w trzech klatkach animacji](img/01_lampki.png)

Ten tutorial prowadzi od plików STL do lampki wiszącej na ścianie. Obie lampki buduje się tak samo. Różnią się kształtem, liczbą diod i ich kolejnością.

| | Creeper | Jednorożec A80 |
|---|---|---|
| Wymiary | 187 × 363 × 40 mm | 287 × 270 × 40 mm |
| Diody | 148, w 18 odcinkach | 126, w 19 odcinkach |
| Części | głowa (`head_*`) + tułów (`body_*`) | góra (`top_*`) + dół (`bottom_*`) |
| Inserty i śruby M3 | 10 | 12 |

**Kolejność pracy:** [pliki](#1-które-pliki-do-której-lampki) → [druk](#2-druk) → [inserty](#3-montaż-insertów) → [soft na ESP](#4-wgranie-softu) → [Wi-Fi](#5-łączenie-z-wi-fi) → [animacje](#6-wgranie-animacji-i-ustawień) → [LED i lutowanie](#7-taśma-led-i-lutowanie) → [montaż](#8-montaż-elementów)

Soft wgraj na ESP **przed lutowaniem**. Po zamknięciu obudowy nie ma dostępu do USB, a kolejne zmiany robi się przez Wi-Fi.

## 1. Które pliki do której lampki

Creeper jest w [`creeper/model/`](../../creeper/model/), a jednorożec w [`unicorn/model_A80/`](../../unicorn/model_A80/). Na jedną lampkę drukujesz 12 plików STL, czyli 10 wydruków, bo front i jego linie drukują się razem. Każda część mieści się na stole 256 × 256 mm.

| Część | Creeper (głowa / tułów) | Jednorożec (góra / dół) | Filament |
|---|---|---|---|
| Rama | [head](../../creeper/model/head_frame_PETG_green.stl) / [body](../../creeper/model/body_frame_PETG_green.stl) | [top](../../unicorn/model_A80/top_frame_PETG_sakura_pink.stl) / [bottom](../../unicorn/model_A80/bottom_frame_PETG_sakura_pink.stl) | PETG zielony / Sakura Pink |
| **Front, kolor 1** | [head](../../creeper/model/head_front_PETG_natural.stl) / [body](../../creeper/model/body_front_PETG_natural.stl) | [top](../../unicorn/model_A80/top_front_PETG_natural.stl) / [bottom](../../unicorn/model_A80/bottom_front_PETG_natural.stl) | PETG naturalny |
| **Front, kolor 2 (linie)** | [head](../../creeper/model/head_front_lines_PETG_black.stl) / [body](../../creeper/model/body_front_lines_PETG_black.stl) | [top](../../unicorn/model_A80/top_front_lines_PETG_CF.stl) / [bottom](../../unicorn/model_A80/bottom_front_lines_PETG_CF.stl) | PETG czarny / PETG-CF |
| Przegrody | [head](../../creeper/model/head_dividers_PETG_white.stl) / [body](../../creeper/model/body_dividers_PETG_white.stl) | [top](../../unicorn/model_A80/top_dividers_PETG_white.stl) / [bottom](../../unicorn/model_A80/bottom_dividers_PETG_white.stl) | PETG biały |
| Płyta LED | [head](../../creeper/model/head_LED_plate_PETG_white.stl) / [body](../../creeper/model/body_LED_plate_PETG_white.stl) | [top](../../unicorn/model_A80/top_LED_plate_PETG_white.stl) / [bottom](../../unicorn/model_A80/bottom_LED_plate_PETG_white.stl) | PETG biały |
| Pokrywa tylna | [head](../../creeper/model/head_cover_PETG_green.stl) / [body](../../creeper/model/body_cover_PETG_green.stl) | [top](../../unicorn/model_A80/top_cover_PETG_sakura_pink.stl) / [bottom](../../unicorn/model_A80/bottom_cover_PETG_sakura_pink.stl) | PETG zielony / Sakura Pink |

Pliki `.step` o tych samych nazwach służą do edycji, np. w Fusion 360. Do druku ich nie potrzebujesz.

<details>
<summary><b>Co kupić na jedną lampkę</b></summary>

| Co | Creeper | Jednorożec |
|---|---|---|
| Taśma WS2812B **5 V**, 60 LED/m, IP30, PCB 10 mm | 2,5 m | 2,1 m |
| ESP32-S3 SuperMini, 4 MB flash | 1 | 1 |
| 74AHCT125N (DIP-14), płytka uniwersalna 40 × 30 mm | 1 + 1 | 1 + 1 |
| Rezystor 330 Ω, kondensator 1000 µF / 10 V | 1 + 1 | 1 + 1 |
| Zasilacz 5 V 6 A, gniazdo DC 5,5/2,1 na przewodzie | 1 + 1 | 1 + 1 |
| Insert M3 (⌀ zewn. ok. 4,6 mm, długość do 5,7 mm) | 10 | 12 |
| Śruba M3 × 8, łeb stożkowy (DIN 7991) | 10 | 12 |
| Kołek ⌀3 × 12 mm | 4 | 6 |
| Przewód silikonowy 22 AWG w 3 kolorach i 18 AWG na zasilanie | ok. 3 m każdego koloru + 1 m | ok. 3 m każdego koloru + 1 m |
| Opcja: dotyk TTP223 (ok. 15 × 11 mm), mikrofon INMP441, buzzer pasywny | po 1 | po 1 |
| PETG na ramy i pokrywy | ok. 530 g | ok. 570 g |
| PETG biały | ok. 470 g | ok. 495 g |
| PETG naturalny | ok. 95 g | ok. 85 g |
| PETG czarny lub PETG-CF | kilka gramów | kilka gramów |

Do tego klej CA albo epoksydowy, lutownica, miernik i kabel USB-C **z transmisją danych**. Ceny są w [`bom/shopping_list.xlsx`](../../bom/shopping_list.xlsx), ale ilości bierz z tej tabeli: arkusz powstał przed ostatnią wersją modeli.

</details>

## 2. Druk

Ustawienia wspólne: dysza 0,4 mm, warstwa 0,2 mm, bez podpór. PETG najpierw wysusz (65 °C, 4–6 h).

| Część | Jak położyć | Ustawienia |
|---|---|---|
| Rama | tak jak w pliku (kołnierzem do stołu) | standardowe |
| **Front (2 kolory)** | tak jak w pliku (licem do stołu) | wypełnienie 100%, wolna pierwsza warstwa |
| Przegrody | tak jak w pliku | 3 obrysy, bez wypełnienia |
| **Płyta LED** | **obróć o 180°, kanałami do góry** | 3 warstwy dołu i góry, wypełnienie 15% |
| Pokrywa | tak jak w pliku (stroną ściany do stołu) | standardowe |

Biały PETG: dysza 240 °C (pierwsza warstwa 245 °C), stół 75–80 °C, chłodzenie 30–40%. Na gładkim PEI użyj kleju jako separatora.

### Front w dwóch kolorach

![Druk dwukolorowy](img/02_druk_dwukolorowy.png)

W Bambu Studio (w OrcaSlicer podobnie):

1. Dodaj filamenty: **1 = PETG naturalny**, **2 = PETG czarny** (w jednorożcu może być PETG-CF).
2. Zaznacz **oba** pliki naraz, np. `head_front_PETG_natural.stl` i `head_front_lines_PETG_black.stl`, i przeciągnij je na stół.
3. Na pytanie, czy wczytać je jako jeden obiekt z wieloma częściami, odpowiedz **Tak**. Pliki mają wspólne współrzędne, więc linie same trafią na miejsce.
4. Na liście obiektów przypisz części `…_natural` filament 1, a części `…_lines_…` filament 2.
5. Ustaw wypełnienie 100% oraz 0,2 mm dla warstwy i pierwszej warstwy.
6. Potnij i obejrzyj podgląd. Czarny ma być **tylko na warstwach 1 i 2**, a od 3. warstwy wszystko ma być naturalne.
7. Powtórz to dla drugiej połówki frontu.

Jeśli linie wyszły obok płytki, pliki wczytały się osobno. Usuń je i dodaj jeszcze raz razem. PETG-CF ściera mosiądz, więc wymaga dyszy ze stali hartowanej. Zwykły czarny PETG jej nie potrzebuje.

## 3. Montaż insertów

![Inserty M3](img/03_inserty.png)

Zrób to na pustych ramach, zanim cokolwiek do nich włożysz.

1. Połóż ramę licem na stole. Otwory ⌀4,2 mm są w słupkach przy ściankach, 3 mm poniżej tylnej krawędzi.
2. Rozgrzej lutownicę do ok. 245 °C. Najlepszy jest grot do insertów, zwykły stożkowy też wystarczy.
3. Postaw insert cieńszym końcem na otworze i wprowadź go prosto, z lekkim dociskiem, na ok. 90% głębokości.
4. Resztę dociśnij płaskim, zimnym metalem do równa ze słupkiem i przytrzymaj kilka sekund.
5. Po ostygnięciu wkręć na próbę śrubę M3. Insert, który wystaje, nie pozwoli domknąć pokrywy.

## 4. Wgranie softu

Lampki działają na [WLED](https://kno.wled.ge/). Obie lampki działają na wersji **16.0.1** i ESP32-S3 SuperMini 4 MB, więc tę polecamy na początek. Nowsza 16.1.0 (24.12.2026) zawiera poprawki bezpieczeństwa, ale nie była jeszcze sprawdzona z tym projektem. Przyjmuje zmiany ustawień tylko pod adresem IP albo lokalną nazwą, np. `creeper.local`.

> **Nigdy nie podłączaj jednocześnie USB i zasilacza 5 V.** Prąd z zasilacza może popłynąć do komputera.

| | A: gotowy WLED | B: własny firmware |
|---|---|---|
| Trudność | kilka kliknięć w przeglądarce | trzeba zbudować w PlatformIO |
| Creeper | wszystkie animacje z repo | dodatkowo wybuch na głośny dźwięk, tryb nocny, buzzer |
| Jednorożec | działają presety 2, 3, 4 i 7 | działają wszystkie, także 5, 6 i 20 |

### A. Gotowy WLED z przeglądarki

1. Podłącz samo ESP do komputera kablem USB-C.
2. Otwórz <https://install.wled.me> w Chrome albo Edge na komputerze.
3. Wybierz wersję 16.0.1 (albo nowszą stabilną), kliknij **Install** i wskaż port z ESP.
4. Zgódź się na wyczyszczenie pamięci i poczekaj do końca.

Jeśli portu nie widać, przytrzymaj na płytce **BOOT**, naciśnij i puść **RESET**, potem puść **BOOT**. Sprawdź też kabel, bo wiele kabli USB-C tylko ładuje.

### B. Własny firmware

Potrzebujesz Git, Node.js i [PlatformIO](https://platformio.org/). Repozytoria `cripolampa` i `WLED` mają leżeć obok siebie:

```bash
git clone https://github.com/3ehu/cripolampa.git
git clone https://github.com/wled/WLED.git
cd WLED
git checkout v16.0.1
cp -r ../cripolampa/firmware/usermods/creeper_explosion usermods/
cp ../cripolampa/firmware/platformio_override.ini .
npm ci
pio run -e creeper_s3 -t upload     # buduje i wgrywa przez USB
```

Ten sam firmware pasuje do obu lampek. Przy kolejnych zmianach zbuduj go przez `pio run -e creeper_s3` i wgraj plik `build_output/firmware/creeper_s3.bin` przez Wi-Fi: **Config → Security & Updates → Manual OTA Update**. Gdy lampka odrzuca aktualizację, sprawdź, czy komputer jest w tej samej podsieci.

## 5. Łączenie z Wi-Fi

1. Zasil ESP, na razie przez USB.
2. Telefonem połącz się z siecią **WLED-AP**, hasło `wled1234`.
3. Otwórz <http://4.3.2.1>, a potem **Config → WiFi Setup**.
4. Wybierz domową sieć **2,4 GHz** (ESP32-S3 nie obsługuje 5 GHz) i wpisz hasło.
5. W polu mDNS wpisz `creeper` albo `jednorozec`. Zmień też hasło sieci WLED-AP, bo domyślne jest wszędzie takie samo.
6. Kliknij **Save & Connect** i wróć telefonem do domowej sieci.
7. Otwórz <http://creeper.local> albo <http://jednorozec.local>.

Jeśli adres `.local` nie działa, znajdź lampkę w aplikacji WLED albo na liście urządzeń w routerze i użyj jej adresu IP. Gdy hasło było błędne, sieć WLED-AP pojawi się znowu i możesz je poprawić.

## 6. Wgranie animacji i ustawień

Potrzebujesz Pythona 3 i tego repozytorium na komputerze. Komendy uruchamiaj w głównym folderze `cripolampa`. Zamiast `creeper.local` możesz podać adres IP.

### Creeper

```bash
curl -H "Content-Type: application/json" -d @creeper/wled_creeper/wled/cfg.json http://creeper.local/json/cfg
python creeper/wled_creeper/upload_wifi.py creeper.local
```

W Windows PowerShell pierwsza komenda wygląda tak:

```powershell
curl.exe -H "Content-Type: application/json" -d "@creeper/wled_creeper/wled/cfg.json" http://creeper.local/json/cfg
```

Pierwsza komenda ustawia 148 diod na GPIO4, limit prądu 4,5 A i matrycę 10 × 20. Druga wgrywa GIF-y i presety, a na końcu włącza pokaz. Nie wgrywaj do creepera pliku `ledmap.json`. Kolejność diod wynika już z ustawień matrycy.

Jeśli masz czujniki, ustaw je ręcznie:

- **Dotyk:** Config → LED & Hardware → Button 0: GPIO **12**, typ **Pushbutton inverted**. Potem Config → Time & Macros: krótkie naciśnięcie **16** (następna animacja), podwójne **17** (włącz/wyłącz).
- **Mikrofon:** Config → Usermods → AudioReactive: **Generic I2S**, SD **8**, WS **9**, SCK **10**. Potem odłącz i podłącz zasilanie.
- **Tryb nocny (tylko firmware B):** Config → Usermods → CreeperWybuch: `night_preset` ustaw na **13**. Domyślnego presetu 20 nie ma w paczce creepera.

### Jednorożec

```bash
python unicorn/animations_A80/upload.py jednorozec.local
```

Skrypt najpierw zapisuje kopię obecnych ustawień w `backup_before_upload/`. Potem wgrywa mapy diod, presety, dotyk i mikrofon oraz ustawia limit prądu 1,5 A. Jeśli lampka ma świecić jaśniej, podnieś limit w Config → LED & Hardware, najwyżej do 4,5 A przy zasilaczu 6 A.

## 7. Taśma LED i lutowanie

### Schemat

![Schemat połączeń](img/07_schemat.png)

- 74AHCT125N wlutuj **bez podstawki** i krótko przytnij nóżki. Za płytą LED jest tylko ok. 9 mm miejsca.
- Nóżka 1 musi być na GND, inaczej wyjście może być wyłączone i diody nie zaświecą.
- Kondensator daj blisko pierwszej diody.
- Taśma musi być na **5 V**. Taśma 12 V nie pasuje do tego schematu.

### Układ taśmy

Oba rysunki pokazują płytę **od strony diod**, czyli tak, jak leży na stole przy lutowaniu.

![Creeper: układ taśmy](img/04_led_creeper.png)

![Jednorożec: układ taśmy](img/05_led_jednorozec.png)

W jednorożcu trzymaj się tego rysunku, a nie starszego `unicorn/out_A80/unicorn_A80_strip.png`. Kolejność na starszym nie zgadza się z mapą diod wgrywaną do lampki.

### Krok po kroku

1. Potnij taśmę na odcinki z listy na rysunku. Tnij tylko na liniach cięcia.
2. Odcinki ułóż na sucho w kanałach. Strzałki na taśmie mają iść tak jak na rysunku, w sąsiednich kolumnach na przemian.
3. Rowek w poprzek płyty wyznacza środkową linię cięcia. Dopasuj do niego taśmę, a potem ją przyklej. Pady na końcach mają leżeć nad nacięciami płyty.
4. Przylutuj mostki w kolejności numerów w niebieskich kółkach.

![Lutowanie mostka](img/06_lutowanie_mostka.png)

5. Doprowadź 5 V i GND do obu miejsc w czerwonych kółkach. Do diody 0 podłącz też dane.
6. W creeperze zostaw przewód między diodą 83 a 84 rozłączony albo na złączu JST. Połączysz go przez przepust po włożeniu płyt. Sprawdź wcześniej, czy wtyczka mieści się w otworze 12 × 6 mm.

Dłuższe mostki, np. z nogi do głowy jednorożca, odmierz na płycie i dodaj ok. 1 cm zapasu.

### Test przed montażem

1. Zmierz miernikiem, czy między 5 V i GND nie ma zwarcia.
2. **Odłącz USB** i włącz zasilacz 5 V.
3. Creeper: włącz preset **15 Test tasmy**. Światło ma iść kolejno od prawej stopy do głowy.
4. Jednorożec: włącz preset **3 Prosty jednorozec**. Kolory mają się zgadzać z [tym obrazkiem](../../unicorn/out_A80/unicorn_A80_day_on.png).

| Objaw | Co sprawdzić |
|---|---|
| Nic nie świeci, a WLED działa | przewód danych przy DIN, nie DOUT; 5 V na pierwszej diodzie; nóżka 1 układu na GND |
| Świeci do pewnego miejsca | mostek za ostatnią działającą diodą i kierunek strzałek na następnym odcinku |
| Obraz jest rozsypany | kolejność i kierunek odcinków względem rysunku |
| Czerwony i zielony są zamienione | Config → LED & Hardware → Color Order |
| Lampka restartuje się przy jasnych scenach | zasilacz, grubość przewodów, limit prądu w WLED |

## 8. Montaż elementów

Wszystkie warstwy wkładasz **od tyłu** ramy, w kolejności numerów.

| Creeper | Jednorożec |
|---|---|
| ![Creeper: kolejność montażu](../../creeper/model/assembly_exploded.png) | ![Jednorożec: kolejność montażu](../../unicorn/model_A80/assembly_exploded.png) |

1. **Sklej ramy.** Włóż kołki ⌀3 × 12 mm (creeper 4, jednorożec 6), dodaj klej CA albo epoksydowy i złóż połówki na płaskim stole. Poczekaj, aż klej zwiąże.
2. **Wklej czujniki** (jeśli je masz), zanim włożysz front. Miejsca są na rysunku poniżej.
   - TTP223: gładką stroną do prawej ścianki, w kieszeń za wytłoczonym pierścieniem.
   - INMP441: otworem w płytce do otworu w ściance, z pierścieniem z pianki ok. 0,8 mm. W creeperze to lewa ścianka tułowia, w jednorożcu spód środkowej nogi.
3. **Włóż fronty**, czarną siatką do kołnierza ramy.
4. **Włóż przegrody.** Dociskają front.
5. **Włóż płytę LED**, diodami do przegród. W jednorożcu obie połówki wkładasz razem, bo łączy je taśma. W creeperze przeciągnij przewody przez przepust w spodzie głowy i połącz diodę 83 z 84 oraz zasilanie głowy.
6. **Przygotuj pokrywę z elektroniką** (tułów creepera albo dół jednorożca). Wklej ESP i płytkę z 74AHCT125N w kieszenie, elementami do pokrywy. Użyj kleju na gorąco albo taśmy dwustronnej.
7. **Wprowadź kabel zasilania** przez otwór 6,4 mm od dołu: w creeperze między stopami, w jednorożcu w przedniej nodze. Zepnij go opaską na dwóch słupkach w pokrywie.
8. **Zrób ostatni test**, zanim zamkniesz pokrywy: wszystkie diody, dotyk, mikrofon i Wi-Fi.
9. **Przykręć pokrywy** śrubami M3 × 8. Ułóż przewody w przerwach między żebrami. Jeśli pokrywa odstaje, nie dociągaj jej na siłę, tylko sprawdź, co ją blokuje.
10. **Powieś lampkę** na 4 wkrętach z łbem do 8 mm, w dziurkach od klucza w pokrywach.

![Miejsca czujników i elektroniki](../../electronics_extras/placement_INMP441_TTP223.png)

Czujnik dotyku kalibruje się przy włączaniu zasilania, więc nie dotykaj wtedy ścianki z pierścieniem.

---

Więcej szczegółów (po angielsku): [creeper](../../creeper/model/README.md), [jednorożec](../../unicorn/model_A80/README.md), [animacje creepera](../../creeper/animations/README.md), [firmware](../../firmware/README.md). Rysunki z tego tutorialu generuje [`figures.py`](figures.py).

Projekt fanowski, niezwiązany z Mojang ani Microsoft.
