# Jednorożec A80: model 3D do druku

Lampa ścienna 287 × 270 × 40 mm, siatka 16 × 15 pikseli po 16,7 mm, 126 diod WS2812B (taśma 60 LED/m, PCB 10 mm, IP30) w 19 pionowych odcinkach, dokładnie jak w `dane.json` i rysunkach z `out_A80/`. Budowa taka sama jak w creeperze (`postac/`).

Lampa nie mieści się w całości na stole 256 mm, więc każda część jest podzielona na **góra** (głowa z szyją) i **dół** (tułów, nogi, ogon). Podział idzie po granicy pikseli między wierszami 7 i 8 (z dwoma schodkami po 10 mm przy szyi i pod głową), więc rozstaw diod się nie zmienia, a taśma przechodzi przez podział bez przerwy. Największa część ma 237 × 137 × 40 mm.

## Pliki

- `jednorozec_A80_zlozenie.step`: całe złożenie z kolorami, do Fusion 360.
- `gora_*` i `dol_*` (.step i .stl): części osobno. STL są ustawione do druku (front licem do stołu, rama kołnierzem do stołu, pokrywa stroną od ściany do stołu).
- `../jednorozec_A80_STL.zip`: wszystkie STL w jednym pliku.
- `ledmap.json`: mapa diod dla WLED (macierz 16 × 15, kolejność fizyczna: kolumny od lewej, pierwsza z góry w dół, serpentyna).
- `_czesci.json`: wymiary i objętości części, położenie kołków i słupków.
- `../jednorozec_A80_model.py`: model parametryczny CadQuery. `../render_A80.py`: rendery.

## Części (każda ×2: góra i dół)

| Część | Materiał | Uwagi |
|---|---|---|
| `rama_PETG_sakura_pink` | PETG Sakura Pink | kontur 10 mm, kołnierz 2 mm zasłania pola bez diod; druk kołnierzem do stołu, bez podpór |
| `front_PETG_natural` + `front_linie_PETG_CF` | PETG naturalny + PETG-CF czarny | jeden obiekt dwukolorowy (te same współrzędne): front 1,6 mm, siatka pikseli 0,8 mm wtopiona 0,4 mm w lico; licem do stołu, 100% wypełnienia |
| `przegrody_PETG_biale` | PETG biały | kratownica 24 mm (odległość LED od dyfuzora), ścianki 1,2 mm |
| `plyta_LED_PETG_biala` | PETG biały | kanały 10,6 × 0,6 mm pod taśmę, nacięcia 7 mm na przewody na końcach każdego odcinka: zaczynają się 2,5 mm pod taśmą od linii cięcia (pady lutownicze leżą nad nacięciem) i są otwarte do krawędzi płyty; rowek 1 × 1 mm w poprzek płyty na środkowej linii cięcia taśmy (do pozycjonowania odcinków); luz 0,4 mm na obwodzie |
| `pokrywa_PETG_sakura_pink` | PETG Sakura Pink | żebra dociskają płytę LED (z przerwami na przewody), wkręty wpuszczane |

Orientacyjnie filamentu (z objętości STL): PETG Sakura Pink ok. 570 g, PETG naturalny ok. 85 g, PETG-CF kilka gramów, PETG biały ok. 495 g. Ramy i pokrywy w dużej części drukują się jako pełne ścianki, więc rzeczywiste zużycie będzie trochę niższe.

**Białe PETG (przegrody i płyta LED)**: dysza 240 °C (pierwsza warstwa 245 °C), stół 75–80 °C (PEI teksturowany, a na gładkim klej jako separator, żeby PETG nie wyrwało powłoki), chłodzenie 30–40 % (na mostkach do 60 %), ścianki do ok. 150 mm/s. Przegrody: krawędzią do stołu, 3 obrysy (ścianka 1,2 mm = 3 × 0,4), bez wypełnienia i podpór. Płyta LED: kanałami do góry, 3 warstwy dołu i góry, 15 % wypełnienia. Filament wysuszyć (65 °C, 4–6 h), bo wilgotne PETG nitkuje między ściankami kratownicy; przy nitkach zejść z temperaturą o 5 °C.

## Elektronika

- **ESP32-S3 SuperMini** i **płytka uniwersalna 40 × 30 mm z 74AHCT125N (DIP-14)** leżą w kieszeniach po wewnętrznej stronie dolnej pokrywy (na środku tułowia), ustalone narożnikami. Mocowanie: klej na gorąco albo taśma dwustronna.
- Między płytą LED a pokrywą jest 7 mm, a kieszeń płytki ma 2 mm, czyli razem ok. 9 mm. **74AHCT125N trzeba wlutować bezpośrednio w płytkę (bez podstawki)**, piny przyciąć krótko, płytka elementami do pokrywy. Z podstawką się nie zmieści.
- WLED najlepiej wgrać przed montażem. Potem aktualizacje przez Wi-Fi (OTA), bo USB-C nie jest wyprowadzone na zewnątrz.
- **Zasilanie**: otwór 6,4 mm w spodzie przedniej nogi (kolumny 9-10), kabel z gniazdem DC 5,5/2,1 na przewodzie (jak w creeperze), odciążony opaską na dwóch słupkach w pokrywie. Gniazdo panelowe 8 mm się nie zmieści, bo jego nakrętka jest większa niż 7 mm wolnej przestrzeni za płytą LED.
- **TTP223 (opcja)**: kieszeń 16 × 11,5 × 3,6 mm od środka w prawej ściance tułowia (pod głową). Zostaje 1,4 mm PETG, przez które działa dotyk. Na zewnątrz ścianki jest wytłoczony pierścień, który pokazuje, gdzie dotknąć. Moduł 15 × 11 mm wklej padem do ścianki, zanim włożysz kratownicę. Bez TTP223 kieszeń zostaje pusta i niczemu nie przeszkadza.
- **INMP441 (opcja, mikrofon I2S do efektów audio WLED)**: kieszeń 14,5 × 14,5 × 3,6 mm od środka w spodzie środkowej nogi (kolumna 7), otwór akustyczny ⌀1,5 mm w dół z pogłębieniem ⌀3 × 0,6 mm od zewnątrz. Zostaje 1,4 mm ścianki. Moduł wklej otworem w PCB do ścianki (MEMS do środka), z pierścieniem z pianki ok. 0,8 mm wokół otworu jako uszczelką, zanim włożysz kratownicę. Przewody lutowane bezpośrednio, bez goldpinów. Okablowanie do ESP32-S3: VDD → 3V3, GND → GND, L/R → GND, SCK → GPIO11, WS → GPIO10, SD → GPIO9 (ok. 7 cm). W WLED: AudioReactive, „Generic I2S”, piny 9/10/11.
- **TTP223 → ESP**: VCC → 3V3, GND → GND, I/O → GPIO12; w WLED przycisk 0 na GPIO12, typ „Pushbutton inverted”. Moduł BTE-487 (14,7 × 11 mm) wkleja się gładką stroną do ścianki, zworki A/B bez zmian.

## Montaż

Podgląd: `montaz_rozstrzelony.png` (warstwy w kolejności montażu, z materiałami) i `montaz_animacja.gif` (składanie krok po kroku). Generuje je `../render_montaz.py`.


1. **Ramy**: skleić górę z dołem (CA albo epoksyd) na 6 kołkach ⌀3 × 12 mm (otwory 3,1 × 7 mm w każdej połówce, po 3 w lewej i prawej ściance przy podziale).
2. (opcja) Wkleić TTP223 do kieszeni w prawej ściance tułowia i INMP441 do kieszeni w spodzie środkowej nogi.
3. **Fronty**: włożyć od tyłu obie połówki frontu licem do kołnierza. Czarna linia na podziale należy do dolnej połówki, więc szew wypada na linii siatki.
4. **Kratownice**: włożyć obie połówki, dociskają front.
5. **Płyta LED**: położyć obie połówki obok siebie na stole, nakleić taśmę w kanały (odcinki przechodzą przez podział bez cięcia), polutować mostki między kolumnami przez nacięcia na końcach płyty i włożyć całość za kratownice.
6. Łańcuch danych: sterownik → 74AHCT125N → rezystor 330 Ω → pierwsza dioda (lewa kolumna ogona, od góry), dalej kolumnami w prawo wg `ledmap.json`. Kondensator 1000 µF przy pierwszej diodzie. Zasilanie 5 V doprowadzić do początku i do końca taśmy.
7. **Pokrywy**: 12 wtopek M3 (otwór 4,2 × 6 mm) w słupkach ramy (5 w górze, 7 w dole), wkręty M3 × 8 wpuszczane (DIN 7991).
8. **Na ścianie**: 4 dziurki od klucza (po 2 w każdej pokrywie, na tej samej wysokości) na wkręty z łbem do 8 mm.

## Zmiana 6.12.2026: słupki pod wtopki

Słupki pod wtopki stały w pierwszej wersji w środku ramy i blokowały wsuwanie frontu, przegród i płyty LED od tyłu. Teraz stoją w pasie kołnierza (poza pikselami) i wchodzą w ściankę ramy na całej głębokości. Front, przegrody i płyta LED mają w tych miejscach wycięcia z luzem 0,2 mm, schowane za kołnierzem, więc z przodu ich nie widać. Pokrywa ma przy każdym wkręcie języczek, który wchodzi we wgłębienie w ściance. Kolizje przy wsuwaniu każdej części sprawdzone w modelu: 0 mm³.

## Zmiana parametrów

Wszystko liczy się z `ART` (sylwetka) i stałych na początku `jednorozec_A80_model.py`: głębokość, grubość ścian, luzy, położenie słupków (`BOSS_CELLS`), elektroniki (`PERF`, `ESP`), kabla i TTP223. Uruchomienie: `python3 jednorozec_A80_model.py`, potem `python3 render_A80.py`.

## Zmiana 8.12.2026: kieszeń na mikrofon INMP441

Rama dolna ma kieszeń na INMP441 z otworem akustycznym (opis w sekcji Elektronika), a żebra pokrywy omijają to miejsce. Pozostałe części bez zmian. Kolizje przy wsuwaniu sprawdzone w modelu: 0 mm³.
