# Jednorożec A: propozycje animacji pod WLED

Wersja A: prosta siatka 20 × 19, 186 diod WS2812B w pionowych kolumnach (serpentyna od lewej kolumny, pierwsza kolumna z góry w dół).

Podglądy GIF nie są rysowane „na oko”. Każda klatka jest liczona wzorami efektów WLED (Solid, Blink, Breathe, Rainbow, Running) na kolejności diod z `ledmap.json`. Tak powinno to wyglądać na lampie po wgraniu plików, z dokładnością do jasności i gammy.

## Pliki

| Plik | Co to jest |
|---|---|
| `0_wszystkie.gif`, `0_kadry.png` | wszystkie 6 animacji obok siebie |
| `1_…gif` … `6_…gif` | podgląd każdej animacji osobno (ok. 6 s, w pętli) |
| `segmenty_mapa.png` | które piksele należą do którego segmentu i jaki mają numer logiczny |
| `ledmap.json` | mapa diod „grupy” (domyślna, używana przez presety 1–4 i 6) |
| `ledmap1.json` | mapa „kolumny” (kolejność fizyczna, tylko preset 5) |
| `presets.json` | gotowe presety 1–6 i playlista 10 „Pokaz (cykl)” |
| `presety/*.json` | to samo, każdy preset osobno (do wklejenia jako komenda API) |
| `segmenty.json` | granice segmentów |
| `animacje_wled.py` | skrypt, który generuje wszystko powyżej |

## Na czym to polega: mapa LED

Grzywa, róg czy oko nie leżą na taśmie w jednym kawałku, bo taśma idzie kolumnami. `ledmap.json` przestawia kolejność diod tak, że w WLED każda część jednorożca jest jednym ciągłym zakresem. Dzięki temu wystarczą zwykłe segmenty 1D i standardowe efekty.

| # | Segment | Diody (logiczne) | Liczba | Kolejność wewnątrz |
|---|---|---|---|---|
| 0 | Grzywa i ogon | 0–54 | 55 | od końca ogona do grzywki na czole |
| 1 | Róg | 55–59 | 5 | od nasady do czubka |
| 2 | Oko | 60 | 1 | |
| 3 | Chrapy | 61 | 1 | |
| 4 | Ciało (biel) | 62–139 | 78 | od rogu coraz dalej |
| 5 | Cień (lawenda) | 140–153 | 14 | od rogu coraz dalej |
| 6 | Noga tylna (bliższa) | 154–159 | 6 | para A |
| 7 | Noga przednia dalsza | 160–165 | 6 | para A |
| 8 | Noga tylna dalsza | 166–171 | 6 | para B |
| 9 | Noga przednia (bliższa) | 172–177 | 6 | para B |
| 10 | Kopyta | 178–185 | 8 | |

Kolejność „od rogu coraz dalej” w ciele sprawia, że zwykły efekt Running rozchodzi się falami od rogu po całej sylwetce.

## Ustawienie WLED (raz)

1. **Config → LED Preferences**: 1 wyjście, typ WS2812B (GRB), **Length 186**, pin danych jak w sterowniku. Matryca 2D wyłączona (zostaje 1D).
2. Tamże **ogranicznik prądu (ABL)**: ustaw na wydajność zasilacza minus zapas, np. 5000 mA dla zasilacza 5 V 6 A. Teoretyczne maksimum lampy przy pełnej bieli to 11,2 A.
3. Otwórz `http://<ip-lampy>/edit` i wgraj `ledmap.json` oraz `ledmap1.json`. Po wgraniu zrestartuj WLED (Config → Security & Updates → Reboot, albo odłącz zasilanie).
4. **Config → Security & Updates → Restore presets**: wybierz `presets.json`. Pojawi się 6 presetów i playlista.
5. Sprawdzenie: preset 1 powinien wyglądać jak rysunek (biały koń, złoty róg, tęcza w grzywie). Jeśli kolory są pomieszane po całej sylwetce, mapa się nie wczytała (krok 3).

Jeśli wolisz nie nadpisywać swoich presetów, zamiast kroku 4 zrób nowy preset, odznacz „Use current state”, i w polu API wklej zawartość pliku z folderu `presety/`.

## Animacje

Kolory podane jako RGB. „Kolor 1 / Kolor 2” to dwa pierwsze kółka kolorów w segmencie. W każdej animacji segmenty, których nie wymieniono, świecą Solid w kolorach z rysunku: ciało `255,246,250`, cień `214,196,240`, nogi bliższe biel, dalsze `176,156,222`, chrapy `255,140,180`, kopyta `170,140,220`, róg `255,214,90`.

**Mruganie oka** jest we wszystkich animacjach poza 5 i 6: segment Oko, efekt **Blink**, Speed 30, Intensity 12, Kolor 1 `214,196,240` (zamknięta powieka), Kolor 2 `40,30,90` (otwarte oko). Daje krótkie mrugnięcie mniej więcej co 4,5 s. Jeśli oko jest „zamknięte” prawie cały czas, zamień kolory miejscami.

### 1. Spokojna lampka (jasność 110)

Kolory jak na rysunku. Tęcza w grzywie dryfuje bardzo wolno (pełny obrót ok. 30 s), róg łagodnie oddycha, oko mruga. Dobra na co dzień.

| Segment | Efekt | Speed | Intensity | Kolory |
|---|---|---|---|---|
| Grzywa i ogon | Rainbow | 0 | 128 (jedna tęcza na całej długości) | |
| Róg | Breathe | 40 | | K1 `255,214,90`, K2 `255,170,40` |
| Oko | Blink | 30 | 12 | jak wyżej |

### 2. Płynąca tęcza (jasność 140)

Tęcza płynie od grzywki na czole przez grzywę do końca ogona (ok. 4 s na pełny obrót), reszta statyczna.

| Segment | Efekt | Speed | Intensity |
|---|---|---|---|
| Grzywa i ogon | Rainbow | 60 | 128 |
| Oko | Blink | 30 | 12 |

Odwrotny kierunek (od ogona do głowy): zaznacz w segmencie Grzywa i ogon „Reverse”. Większe Intensity daje więcej pasów tęczy naraz.

### 3. Magiczna iskra (jasność 150)

Róg co ok. 1,5 s rozbłyska na biało, a od rogu przez całe ciało rozchodzą się złote fale. Grzywa powoli tęczowa.

| Segment | Efekt | Speed | Intensity | Kolory |
|---|---|---|---|---|
| Grzywa i ogon | Rainbow | 40 | 128 | |
| Róg | Breathe | 200 | | K1 `255,252,225` (błysk), K2 `255,170,40` |
| Ciało | Running | 90 | 72 | K1 `255,205,110` (złota fala), K2 `255,246,250` |
| Cień | Running | 90 | 72 | K1 `235,185,120`, K2 `214,196,240` |
| Oko | Blink | 30 | 12 | |

Intensity w Running ustala szerokość fal (mniej = szersze), Speed ich prędkość.

### 4. Galop (jasność 150)

Nogi zapalają się parami po przekątnej: tylna bliższa z przednią dalszą, potem druga para, ok. dwa kroki na sekundę. Grzywa i ogon migają szybką tęczą „na wietrze”.

| Segment | Efekt | Speed | Intensity | Kolory |
|---|---|---|---|---|
| Grzywa i ogon | Rainbow | 170 | 160 | |
| Noga tylna | Blink | 232 | 128 | K1 biel `255,246,250`, K2 `45,40,60` |
| Noga przednia dalsza | Blink | 232 | 128 | K1 `176,156,222`, K2 `45,40,60` |
| Noga tylna dalsza | Blink | 232 | 128 | K1 `45,40,60`, K2 `176,156,222` |
| Noga przednia | Blink | 232 | 128 | K1 `45,40,60`, K2 biel `255,246,250` |
| Oko | Blink | 30 | 12 | |

Para B ma kolory zamienione miejscami, więc świeci dokładnie wtedy, gdy para A gaśnie. WLED liczy Blink od wspólnego zegara, więc pary trzymają rytm. Szybszy galop: Speed 240.

### 5. Tęczowy jednorożec (jasność 120)

Imprezowo: cała sylwetka w tęczy przesuwającej się od ogona do pyska.

Ten preset przełącza się na `ledmap1.json` (kolejność fizyczna, czyli kolumny od lewej) i ma jeden segment 0–185: **Rainbow**, Speed 90, Intensity 128, **Reverse** zaznaczone. Pozostałe presety wracają do mapy grup, bo mają w sobie `"ledmap":0`.

Jeśli Twoja wersja WLED nie przełącza mapy z presetu (tęcza wygląda wtedy na poszatkowaną), ustaw w tym presecie wszystkie segmenty na **Colorloop**: cała sylwetka zmienia kolor jednocześnie.

### 6. Sen, lampka nocna (jasność 50)

Przyciemnione, chłodniejsze kolory powoli oddychają (cykl ok. 6,5 s), oko zamknięte. Lampka sama gaśnie po 30 minutach.

Wszystkie segmenty: **Breathe**, Speed 0, Kolor 2 czarny, Kolor 1 = kolor z rysunku zmieszany w 25% z `120,140,255`. Grzywa i ogon: Breathe z paletą **Rainbow**. Oko: Kolor 1 `214,196,240` (powieka). W presecie włączony jest **Nightlight**: 30 min, tryb Fade, jasność docelowa 0 (ikona księżyca w aplikacji).

### Playlista 10: Pokaz (cykl)

Presety 1–5 po minucie każdy, w kółko. Dobra na pierwsze wypróbowanie lampy.

## Zmiany

Kolory, prędkości i nowe animacje zmienia się w `animacje_wled.py` (funkcje `p_…` i lista `PRESETS`). Po `python3 animacje_wled.py` przelicza się mapa, presety i wszystkie GIF-y (ok. 1 min). Skrypt korzysta z `../jednorozec.py` i `../animacje.py`.

Kody efektów w `presets.json` (0 Solid, 1 Blink, 2 Breathe, 9 Rainbow, 15 Running) są zgodne z WLED 0.14 i 0.15.
