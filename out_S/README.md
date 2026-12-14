# Cripolampa: 3D model (small head variant S, 143 mm)

- `cripolampa_S_zlozenie.step`: full coloured assembly, opens in Fusion 360 (File > Open > Open from my computer).
- `*.step`: each part separately (for editing in Fusion 360).
- `*.stl`: parts for printing, in print orientation (front lies face down on the bed).
- `../cripolampa.py`: parametric CadQuery model. `python3 cripolampa.py S` or `L` (large 285 mm lamp, 30 LED/m strip).

## Multi-colour printing
- Front: load `front_czarna_siatka.stl` (black grid) and `front_piksele_PETG_natural.stl` (pixels) as one object with parts (same coordinates), black PETG + natural PETG, 100% infill.
- Housing: `obudowa_zielen_baza.stl` + `obudowa_zielen_jasna.stl` + `obudowa_zielen_ciemna.stl` (base, light and dark green) as one object, 3 shades of green PLA. Print front (flange) down, no supports.
- Without a multi-colour printer: print only `obudowa_zielen_baza.stl` and insert/glue tiles or paint it.

## Assembly (front to back)
1. The front goes in from the inside behind the 2 mm flange of the housing.
2. The divider grid (`kratownica_przegrod`, 15 mm) presses the front.
3. LED plate: 8 vertical WS2812B 60 LED/m strips of 8 LEDs, 10.6 mm channels, slots for jumpers at the top and bottom of the columns.
4. The back cover (`pokrywa_tylna`) clamps everything via corner bosses: 4 M3 inserts in the bosses, M3x8 screws.
5. 8 mm DC socket, 7 mm button, M2.5 standoffs 40x30 mm for the controller on the inside of the cover.
