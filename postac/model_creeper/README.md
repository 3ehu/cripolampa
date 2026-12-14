# Creeper (cała postać): model 3D do druku

Lampa ścienna 187 × 363 × 40 mm, siatka 10 × 20 pikseli po 16,7 mm, 148 diod WS2812B (taśma 60 LED/m, PCB 10 mm, IP30) w 18 pionowych odcinkach. Sylwetka jest taka sama jak w `../out/`. Kolejność diod zmieniona 9.12.2026 (start w prawej stopie, opis niżej); `../out/ledmap.json` ma tę samą nową mapę, a animacje z `../animacje/` działają bez poprawek. Budowa i standard jak w jednorożcu A80: zielony PETG gra tu tę rolę, co Sakura Pink w jednorożcu (ramy i pokrywy) (`../../jednorozec/model_A80/`).

Lampa nie mieści się w całości na stole 256 mm, więc każda część jest w dwóch segmentach: **glowa** (153 × 153 mm) i **tulow** ze stopami (187 × 210 mm). Podział idzie po czarnej ściance między głową a tułowiem, więc żaden piksel nie jest przecięty. Głowa stoi na bocznych ściankach tułowia.

## Pliki

- `creeper_zlozenie.step`: całe złożenie z kolorami, do Fusion 360.
- `glowa_*` i `tulow_*` (.step i .stl): części osobno. STL są ustawione do druku (front licem do stołu, rama kołnierzem do stołu, pokrywa stroną od ściany do stołu).
- `../creeper_STL.zip`: wszystkie STL w jednym pliku.
- `ledmap.json`: mapa diod dla WLED (macierz 10 × 20, -1 = brak piksela; patrząc na front: najpierw stopy i tułów od prawej dolnej diody, pionowa serpentyna w lewo, potem głowa od prawej dolnej). Schemat: `../animacje/kolejnosc_tasmy.png`. `ledmap_poprzedni.json`: dawna kolejność (start w lewej stopie).
- `_czesci.json`: wymiary i objętości części, położenie kołków i słupków.
- `../creeper_model.py`: model parametryczny CadQuery. `../render_montaz.py`: wizualizacja montażu.

## Części (każda ×2: głowa i tułów)

| Część | Materiał | Uwagi |
|---|---|---|
| `rama_PETG_zielony` | PETG zielony | kontur 10 mm, kołnierz 2 mm; druk kołnierzem do stołu, bez podpór (słupki pod wkręty idą od kołnierza przez całą głębokość) |
| `front_PETG_natural` + `front_linie_PETG_czarny` | PETG naturalny + PETG czarny | jeden obiekt dwukolorowy (te same współrzędne): front 1,6 mm, siatka pikseli 0,8 mm wtopiona 0,4 mm w lico; licem do stołu, 100% wypełnienia. Na linie można też dać PETG-CF jak w A80 |
| `przegrody_PETG_biale` | PETG biały | kratownica 24 mm (odległość LED od dyfuzora), ścianki 1,2 mm |
| `plyta_LED_PETG_biala` | PETG biały | kanały 10,6 × 0,6 mm pod taśmę, nacięcia 7 mm na przewody na końcach każdego odcinka: zaczynają się 2,5 mm pod taśmą od linii cięcia (pady lutownicze leżą nad nacięciem) i są otwarte do krawędzi płyty; rowek 1 × 1 mm w poprzek płyty na środkowej linii cięcia taśmy (do pozycjonowania odcinków); luz 0,4 mm na obwodzie |
| `pokrywa_PETG_zielony` | PETG zielony | żebra dociskają płytę LED (z przerwami na przewody), wkręty wpuszczane |

Orientacyjnie filamentu (z objętości STL): PETG zielony ok. 530 g, PETG czarny tylko kilka gramów (linie siatki), PETG naturalny ok. 95 g, PETG biały ok. 470 g. Ramy i pokrywy w dużej części drukują się jako pełne ścianki, więc rzeczywiste zużycie będzie trochę niższe.

Wszystko jest na stół Bambu 256 mm, dysza 0,4, warstwa 0,2. Front: pierwsza warstwa powoli, bo od niej zależy wygląd lica.

**Białe PETG (przegrody i płyta LED)**: dysza 240 °C (pierwsza warstwa 245 °C), stół 75–80 °C (PEI teksturowany, a na gładkim klej jako separator, żeby PETG nie wyrwało powłoki), chłodzenie 30–40 % (na mostkach do 60 %), ścianki do ok. 150 mm/s. Przegrody: krawędzią do stołu, 3 obrysy (ścianka 1,2 mm = 3 × 0,4), bez wypełnienia i podpór. Płyta LED: kanałami do góry, 3 warstwy dołu i góry, 15 % wypełnienia. Filament wysuszyć (65 °C, 4–6 h), bo wilgotne PETG nitkuje między ściankami kratownicy; przy nitkach zejść z temperaturą o 5 °C.

## Elektronika

- **ESP32-S3 SuperMini** i **płytka uniwersalna 40 × 30 mm z 74AHCT125N (DIP-14)** leżą w kieszeniach po wewnętrznej stronie pokrywy tułowia, ustalone narożnikami. Mocowanie: klej na gorąco albo taśma dwustronna.
- Między płytą LED a pokrywą jest 7 mm, a kieszeń płytki ma 2 mm, czyli razem ok. 9 mm. **74AHCT125N trzeba wlutować bezpośrednio w płytkę (bez podstawki)**, piny przyciąć krótko, płytka elementami do pokrywy.
- WLED najlepiej wgrać przed montażem. Potem aktualizacje przez Wi-Fi (OTA), bo USB-C nie jest wyprowadzone na zewnątrz.
- **Zasilanie**: otwór 6,4 mm w spodzie między stopami, kabel z gniazdem DC 5,5/2,1 na przewodzie, odciążony opaską na dwóch słupkach w pokrywie. Zasilacz 5 V 6 A, limit prądu w WLED ok. 4,5 A.
- **TTP223 (opcja)** zamiast przycisku ⌀7 mm z poprzedniej wersji (nakrętka przycisku nie mieści się w 7 mm za płytą LED): kieszeń 16 × 11,5 × 3,6 mm od środka w prawej ściance tułowia (wiersz 12, patrząc na front). Zostaje 1,4 mm PETG, przez które działa dotyk. Na zewnątrz jest wytłoczony pierścień, który pokazuje, gdzie dotknąć. Moduł wklej padem do ścianki, zanim włożysz kratownicę.
- **INMP441 (opcja, mikrofon I2S do efektów audio WLED)**: kieszeń 14,5 × 14,5 × 3,6 mm od środka w lewej ściance tułowia (lustrzanie do TTP223, wiersz 12), otwór akustyczny ⌀1,5 mm w bok z pogłębieniem ⌀3 × 0,6 mm od zewnątrz. Zostaje 1,4 mm ścianki. Moduł wklej otworem w PCB do ścianki (MEMS do środka), z pierścieniem z pianki ok. 0,8 mm wokół otworu jako uszczelką, zanim włożysz kratownicę. Przewody lutowane bezpośrednio, bez goldpinów. Okablowanie do ESP32-S3: VDD → 3V3, GND → GND, L/R → GND, SCK → GPIO11, WS → GPIO10, SD → GPIO9 (ok. 9 cm, nad płytką z 74AHCT125). W WLED: AudioReactive, „Generic I2S”, piny 9/10/11.
- **TTP223 → ESP**: VCC → 3V3, GND → GND, I/O → GPIO12; w WLED przycisk 0 na GPIO12, typ „Pushbutton inverted”. Moduł BTE-487 (14,7 × 11 mm) wkleja się gładką stroną do ścianki, zworki A/B bez zmian.

## Montaż

Podgląd: `montaz_rozstrzelony.png` (warstwy w kolejności montażu, z materiałami) i `montaz_animacja.gif` (składanie krok po kroku).

1. **Ramy**: postawić głowę na tułowiu na 4 kołkach ⌀3 × 12 mm (otwory 4 mm w spodzie głowy i 8 mm w górze bocznych ścianek tułowia, po 2 na stronę) i skleić (CA albo epoksyd). Przewody między segmentami idą przez przepust 12 × 6 mm na środku spodu głowy.
2. (opcja) Wkleić TTP223 do kieszeni w prawej ściance tułowia i INMP441 do kieszeni w lewej ściance tułowia.
3. **Fronty**: włożyć od tyłu oba fronty licem do kołnierza.
4. **Kratownice**: włożyć obie, dociskają front.
5. **Płyty LED**: nakleić taśmę w kanały (18 odcinków), polutować mostki między kolumnami przez nacięcia na końcach płyty i włożyć płyty za kratownice.
6. Łańcuch danych: sterownik → 74AHCT125N → rezystor 330 Ω → pierwsza dioda (prawa stopa, dół, patrząc na front), dalej kolumnami w lewo przez tułów i stopy; z ostatniej kolumny lewej stopy (kończy się na dole) przez przepust do głowy (start: prawa dolna dioda głowy, dalej w lewo), wg `ledmap.json`. Od tyłu strony są odwrócone. Między segmentami złącze JST 3-pin. Kondensator 1000 µF przy pierwszej diodzie. Zasilanie 5 V doprowadzić do obu segmentów.
7. **Pokrywy**: 10 wtopek M3 (otwór 4,2 × 6 mm) w słupkach ramy (4 w głowie, 6 w tułowiu), wkręty M3 × 8 wpuszczane (DIN 7991).
8. **Na ścianie**: 4 dziurki od klucza (po 2 w każdej pokrywie) na wkręty z łbem do 8 mm.

## Zmiana parametrów

Wszystko liczy się ze stałych na początku `creeper_model.py`: sylwetka (`HEAD_G`, `BODY_G`, `FOOT_G`), głębokość, grubość ścian, luzy, słupki (`BOSS_CELLS`), elektronika (`PERF`, `ESP`), kabel i TTP223. Uruchomienie: `python3 creeper_model.py`, potem `python3 render_montaz.py`.

## Zmiana 6.12.2026: słupki pod wtopki

W poprzedniej wersji słupki pod wtopki wystawały do wnętrza ramy i blokowały wsuwanie frontu i przegród od tyłu (płyta LED miała za małe wycięcia). Teraz słupki stoją w pasie kołnierza (poza pikselami) i wchodzą w ściankę ramy na całej głębokości. Front, przegrody i płyta LED mają w tych miejscach wycięcia z luzem 0,2 mm, schowane za kołnierzem. Pokrywa ma przy każdym wkręcie języczek we wgłębieniu ścianki. Kolizje przy wsuwaniu każdej części sprawdzone w modelu: 0 mm³.

## Zmiana 8.12.2026: kieszeń na mikrofon INMP441

Rama tułowia ma kieszeń na INMP441 z otworem akustycznym (opis w sekcji Elektronika), a żebra pokrywy omijają to miejsce. Pozostałe części bez zmian. Kolizje przy wsuwaniu sprawdzone w modelu: 0 mm³.

## Zmiana 9.12.2026: kolejność taśmy od prawej stopy

Taśma zaczyna się w prawej stopie (patrząc na front) i idzie serpentyną w lewo; ostatni pasek lewej stopy przechodzi na prawy pasek głowy. Nowy `ledmap.json` (lustro poprzedniego), funkcja `ledmap()` w `creeper_model.py` liczy już tę kolejność. Geometria bez zmian: nacięcia na przewody są na obu końcach każdego odcinka.
