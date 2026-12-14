# Cripolampa "cała postać" – propozycje animacji

Sześć animacji dla lampy-creepera (148 diod, macierz WLED 10 × 20 z `../model_creeper/ledmap.json`) i siódma, testowa, do sprawdzenia kolejności taśmy.
Każda ma podgląd na nocnym renderze lampy oraz gotowy GIF 10 × 20 px, który WLED potrafi odtworzyć piksel w piksel.

## Pliki

| Folder | Co jest w środku |
|---|---|
| `podglad/anim_*.gif`, `podglad/anim_*.mp4` | podgląd animacji na renderze lampy (noc, z poświatą) |
| `podglad/kadry_*.png` | wybrane kadry obok siebie (szybki rzut oka bez odtwarzania) |
| `wled_gif/*.gif` | GIF-y 10 × 20 px do efektu **Image** w WLED (1 piksel = 1 dioda, kolory już przeliczone na diody) |
| `kolejnosc_tasmy.png` | schemat: numer każdej diody i przebieg taśmy (patrząc na front) |
| `animacje_creeper.py` | generator wszystkiego powyżej; animacje to krótkie funkcje `a_*`, łatwo zmienić tempo i kolory |

## Animacje

| # | Nazwa | Czas pętli | Opis |
|---|---|---|---|
| 1 | **Syczenie i wybuch** (`wybuch`) | 9 s | spokój → coraz szybsze białe miganie (syk) → biały błysk → kula ognia rośnie ze środka tułowia i stygnie od żółci do czerwieni → dym z żarzącymi się iskrami → ciemność → creeper „odbudowuje się" piksel po pikselu od stóp do głowy |
| 2 | **Syczenie** (`syczenie`) | 3 s | trzy narastające białe pulsy i pauza; twarz bieleje słabiej, więc zostaje czytelna. Dobre jako „tryb nerwowy" albo powiadomienie |
| 3 | **Mruganie** (`mruganie`) | 4 s | oczy zasłaniane od góry (powieka w kolorze skóry): jedno mrugnięcie, potem podwójne |
| 4 | **Oddychanie** (`oddychanie`) | 5 s | jasność ciała 25–100 %, fala idzie od stóp do głowy; twarz zostaje ciemna. Najlepsza jako lampka nocna |
| 5 | **Tekstura w ruchu** (`tekstura`) | 6 s | każdy piksel co jakiś czas płynnie przechodzi w inny odcień zieleni, jak żywa tekstura moba; twarz i pazury stoją |
| 6 | **Naładowany creeper** (`naladowany`) | 4 s | przygaszone ciało, po którym płyną ukośnie niebieskie, elektryczne pasy z pojedynczymi iskrami |
| 7 | **Test taśmy** (`test_tasmy`) | 6,6 s | „wąż” biegnie po diodach w kolejności lutowania, od 0 do 147, dioda 0 mruga na biało. Na lampie musi iść tak jak w podglądzie; jeśli skacze, kolejność lutowania nie zgadza się z `ledmap.json` |

## Kolejność taśmy (zmiana 9.12.2026)

Patrząc na front lampy: taśma zaczyna się w **prawej stopie na dole** (dioda 0) i idzie pionową serpentyną kolumnami w lewo: prawa stopa, tułów, lewa stopa (diody 0–83). Ostatnia kolumna lewej stopy kończy się na dole (dioda 83) i przewód idzie przez przepust do **prawej kolumny głowy** (dioda 84, dół), dalej serpentyną w lewo przez głowę (84–147). To dokładne lustro poprzedniej kolejności (start w lewej stopie). Schemat: `kolejnosc_tasmy.png`.

Od tyłu, przy lutowaniu, strony są odwrócone: prawa stopa z frontu to lewa strona płyty, gdy patrzysz na nią od pokrywy.

GIF-y i maska segmentów są w układzie macierzy 2D (x, y), więc po zmianie kolejności wyglądają tak samo. Wystarczy wgrać nowy `ledmap.json` przez `http://<ip>/edit` i zrestartować WLED. Poprzednia mapa została jako `../model_creeper/ledmap_poprzedni.json`.

## Ustawienie w WLED

**Gotowy pakiet dla całej postaci:** `../wled_postac/` (odpowiednik `../glowa_test/`). `python przygotuj.py <obraz.bin>` robi folder `wled/` (`cfg.json`, `presets.json`, `ledmap.json`, 7 GIF-ów z oczami całkiem zgaszonymi, jak w teście głowy) i obraz LittleFS. Gotowy obraz: `../wled_postac/littlefs_postac.bin`. Ustawienia: 148 diod, pin 4, limit 4,5 A, jasność 100, macierz 10 × 20 (kolejność robi `ledmap.json`). Presety 1–6 to animacje, 7 to test taśmy, 10 to playlista animacji 1–6 (domyślna po starcie). Najpierw odpal preset 7 i sprawdź, czy wąż idzie od prawej stopy jak w podglądzie.

Zakładam, że lampa ma już skonfigurowaną macierz 2D 10 × 20 i wgrany `ledmap.json` (Config → 2D Configuration, plik przez `http://<ip>/edit`).

### Sposób A: GIF-y (dokładnie jak w podglądzie) – zalecany dla wybuchu, syczenia i mrugania

1. Wejdź na `http://<ip-lampy>/edit` i wgraj pliki z `wled_gif/` (np. `wybuch.gif`).
2. Na stronie głównej wybierz efekt **Image** dla segmentu 0 (cała macierz).
3. Nazwij segment dokładnie jak plik, np. `wybuch.gif` – efekt Image szuka pliku po nazwie segmentu.
4. Suwak *Speed* zmienia tempo odtwarzania. Zapisz jako preset.

Efekt Image z GIF-ami jest w WLED 0.15 i nowszym na ESP32 (ESP32-C3 też). Jeśli nie ma go na liście efektów, Twoja kompilacja nie ma obsługi GIF: zaktualizuj WLED do oficjalnej wersji 0.15+ dla ESP32-C3 albo użyj sposobu B.

**Wybuch na przycisk:** utwórz playlistę (preset np. nr 10) z jednym wpisem – preset „Wybuch" na 9 s, *Repeat* = 1, a w polu *End preset* wskaż preset, do którego lampa ma wrócić (np. „Oddychanie"). Potem Config → Time & Macros → *Button actions*: krótkie naciśnięcie przycisku = preset 10. To samo działa z Home Assistant albo z timera (np. wybuch o pełnej godzinie).

### Sposób B: wbudowane efekty WLED + maska twarzy

Twarz i pazury trzymają się dzięki segmentom, które leżą na wierzchu segmentu 0 (późniejszy segment nadpisuje wcześniejszy). Wklej to w Preset → *API command* (lub wyślij POST na `/json/state`), a potem zmieniaj już tylko efekt segmentu 0:

```json
{"seg":[
 {"id":0,"start":0,"stop":10,"startY":0,"stopY":20},
 {"id":1,"start":2,"stop":4,"startY":2,"stopY":4,"fx":0,"col":[[0,18,0]],"n":"oko L"},
 {"id":2,"start":6,"stop":8,"startY":2,"stopY":4,"fx":0,"col":[[0,18,0]],"n":"oko P"},
 {"id":3,"start":4,"stop":6,"startY":4,"stopY":7,"fx":0,"col":[[0,18,0]],"n":"usta srodek"},
 {"id":4,"start":3,"stop":4,"startY":5,"stopY":8,"fx":0,"col":[[0,18,0]],"n":"usta L"},
 {"id":5,"start":6,"stop":7,"startY":5,"stopY":8,"fx":0,"col":[[0,18,0]],"n":"usta P"},
 {"id":6,"start":0,"stop":3,"startY":19,"stopY":20,"fx":0,"col":[[0,45,0]],"n":"pazury L"},
 {"id":7,"start":7,"stop":10,"startY":19,"stopY":20,"fx":0,"col":[[0,45,0]],"n":"pazury P"}
]}
```

Kolory segmentu 0 (zieleń creepera): Color 1 `#3CDC28`, Color 2 `#78F050`, Color 3 `#1E8C14`.

| Animacja | Efekt dla segmentu 0 | Ustawienia |
|---|---|---|
| Oddychanie | **Breathe** | Color 1 zielony, Color 2 czarny, Speed ok. 60 |
| Tekstura w ruchu | **Colortwinkles** (albo *Noise 2D*) | paleta *\* Colors Only* lub *\* Color Gradient* (używa trzech zieleni), Speed nisko, Intensity średnio |
| Syczenie | **Breathe** | Color 1 biały, Color 2 zielony, Speed ok. 200 |
| Mruganie | playlista dwóch presetów | „oczy otwarte" (maska jak wyżej, 4 s) i „oczy zamknięte" (segmenty 1–2 wyłączone, `"on":false`, 0,2 s); przejście 0 |
| Naładowany creeper | **Pacifica** | podobny niebiesko-zielony klimat; dokładna wersja tylko z GIF-a |
| Wybuch (przybliżenie) | playlista | Breathe biały/zielony coraz szybciej (3 × 0,8 s) → Solid biały 0,3 s → *Fire 2012* lub *Ripple* z paletą *Lava* 1,5 s → Solid czarny 1 s → preset bazowy z przejściem 2 s |

### Uwagi

- Pełna biel na 148 diodach to ok. 7 A, a limit prądu w WLED jest ustawiony na ok. 4 A. Przy błysku wybuchu WLED sam przygasi diody, więc nic się nie stanie, błysk będzie tylko trochę ciemniejszy niż na podglądzie.
- Twarz na diodach jest ciemnozielona (w GIF-ach ok. `#002C00`, w masce segmentów `#001200`), a nie całkiem zgaszona, żeby przy przezroczystym froncie było widać, że to część głowy. Jeśli wolisz pełną czerń, zmień kolor segmentów na `[0,0,0]`.
- Tempo i kolory zmienisz w `animacje_creeper.py` (np. `EXPL_C` = środek wybuchu, długość pętli w liście `ANIMS`). `python3 animacje_creeper.py` przelicza wszystko w ok. 2 minuty.
