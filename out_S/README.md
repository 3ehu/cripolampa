# Cripolampa - model 3D (wariant S, 143 mm)

- `out_S/cripolampa_S_zlozenie.step` - cale zlozenie z kolorami, do otwarcia w Fusion 360 (Plik > Otworz > Z mojego komputera).
- `out_S/*.step` - kazda czesc osobno (do edycji w Fusion 360).
- `out_S/*.stl` - czesci do druku, w orientacji do druku (front lezy twarza na stole).
- `cripolampa_S_STL.zip` - wszystkie STL w jednym pliku.
- `cripolampa.py` - model parametryczny CadQuery. `python3 cripolampa.py S` albo `L` (duza lampa 285 mm, pasek 30 LED/m).

## Druk wielokolorowy
- Front: zaladuj `front_czarna_siatka.stl` i `front_piksele_PETG_natural.stl` jako jeden obiekt z czesciami (te same wspolrzedne), czarny PETG + naturalny PETG, 100% wypelnienia.
- Obudowa: `obudowa_zielen_baza.stl` + `obudowa_zielen_jasna.stl` + `obudowa_zielen_ciemna.stl` jako jeden obiekt, 3 odcienie zieleni PLA. Druk frontem (kolnierzem) do stolu, bez podpor.
- Bez drukarki wielokolorowej: drukuj tylko `obudowa_zielen_baza.stl` + wstaw/wklej kafelki lub pomaluj.

## Montaz (od frontu do tylu)
1. Front wklada sie od srodka za 2 mm kolnierz obudowy.
2. Kratownica przegrod (15 mm) dociska front.
3. Plyta LED: 8 pionowych paskow WS2812B 60 LED/m po 8 diod, kanaly 10,6 mm, szczeliny na mostki na gorze i dole kolumn.
4. Pokrywa tylna dociska calosc przez slupki w rogach: 4 wtopki M3 w slupkach, wkrety M3x8.
5. Gniazdo DC 8 mm, przycisk 7 mm, dystanse M2.5 40x30 mm pod sterownik po wewnetrznej stronie pokrywy.
