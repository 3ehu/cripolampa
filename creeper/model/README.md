# Creeper (whole figure): 3D model for printing

Wall lamp 187 × 363 × 40 mm, 10 × 20 pixel grid at 16.7 mm, 148 WS2812B LEDs (60 LED/m strip, 10 mm PCB, IP30) in 18 vertical segments. LED order changed on 2026-12-09 (start in the right foot, see below); the animations in `../animations/` work without changes. Construction and standards are the same as the unicorn A80 (`../../unicorn/model_A80/`): green PETG plays the role that Sakura Pink plays in the unicorn (frames and back covers).

The lamp does not fit on a 256 mm bed in one piece, so every part is split into two segments: **glowa** (head, 153 × 153 mm) and **tulow** (body with feet, 187 × 210 mm). The split runs along the black wall between head and body, so no pixel is cut. The head sits on the side walls of the body.

## Files

- `creeper_assembly.step`: full coloured assembly, for Fusion 360.
- `glowa_*` and `tulow_*` (.step and .stl): individual parts. STLs are oriented for printing (front face down, frame flange down, back cover wall side down), except the LED plates: rotate them 180° in the slicer so the strip channels face up.
- `ledmap.json`: LED map for WLED (10 × 20 matrix, -1 = no pixel). Looking at the front: first the feet and body starting from the bottom-right LED, vertical serpentine to the left, then the head from its bottom-right LED. Diagram: `../animations/strip_order.png`.
- `_parts.json`: part dimensions and volumes, positions of pins and bosses.
- `../creeper_model.py`: parametric CadQuery model. `../render_assembly.py`: assembly visualisation.

## Parts (each ×2: head and body)

| Part | Material | Notes |
|---|---|---|
| `rama_PETG_zielony` (frame) | green PETG | 10 mm outline, 2 mm flange; print flange down, no supports (screw bosses run from the flange through the full depth) |
| `front_PETG_natural` + `front_linie_PETG_czarny` (front + grid lines) | natural PETG + black PETG | one two-colour object (same coordinates): 1.6 mm front, 0.8 mm pixel grid inlaid 0.4 mm into the face; face down, 100% infill. PETG-CF can be used for the lines, as in the A80 |
| `przegrody_PETG_biale` (dividers) | white PETG | 24 mm grid (LED to diffuser distance), 1.2 mm walls |
| `plyta_LED_PETG_biala` (LED plate) | white PETG | 10.6 × 0.6 mm channels for the strip, 7 mm wire notches at both ends of every segment: they start 2.5 mm below the strip from the cut line (solder pads sit above the notch) and are open to the plate edge; 1 × 1 mm groove across the plate on the middle cut line of the strip (to position segments); 0.4 mm clearance around the edge |
| `pokrywa_PETG_zielony` (back cover) | green PETG | ribs press the LED plate (with gaps for wires), countersunk screws |

Approximate filament (from STL volumes): green PETG ~530 g, black PETG only a few grams (grid lines), natural PETG ~95 g, white PETG ~470 g. Frames and covers print largely as solid walls, so real usage will be somewhat lower.

Everything fits a Bambu 256 mm bed, 0.4 nozzle, 0.2 layer. Front: slow first layer, because it defines how the face looks.

**White PETG (dividers and LED plate)**: nozzle 240 °C (first layer 245 °C), bed 75–80 °C (textured PEI; on smooth PEI use glue as a release agent so PETG doesn't tear the coating), cooling 30–40 % (up to 60 % on bridges), walls up to ~150 mm/s. Dividers: edge down, 3 perimeters (1.2 mm wall = 3 × 0.4), no infill or supports. LED plate: channels up, 3 bottom and top layers, 15 % infill. Dry the filament (65 °C, 4–6 h), because wet PETG strings between the grid walls; if it strings, lower the temperature by 5 °C.

## Electronics

- **ESP32-S3 SuperMini** and a **40 × 30 mm perfboard with 74AHCT125N (DIP-14)** sit in pockets on the inside of the body's back cover, located by their corners. Fix with hot glue or double-sided tape.
- There are 7 mm between the LED plate and the cover, and the board pocket adds 2 mm, about 9 mm in total. **Solder the 74AHCT125N directly to the board (no socket)**, trim the pins short, components facing the cover.
- Flash WLED before assembly. Later updates go over Wi-Fi (OTA), because USB-C is not accessible from outside.
- **Power**: 6.4 mm hole in the bottom between the feet, cable with an inline 5.5/2.1 DC socket, strain-relieved with a cable tie on two posts in the cover. 5 V 6 A supply, WLED current limit about 4.5 A.
- **TTP223 (optional)** instead of the ⌀7 mm push button of the earlier version (the button nut does not fit in the 7 mm behind the LED plate): 16 × 11.5 × 3.6 mm pocket from the inside in the right wall of the body (row 12, looking at the front). 1.4 mm of PETG remains, and touch works through it. An embossed ring on the outside shows where to touch. Glue the module pad-side to the wall before inserting the grid.
- **INMP441 (optional, I2S microphone for WLED audio effects)**: 14.5 × 14.5 × 3.6 mm pocket from the inside in the left wall of the body (mirroring the TTP223, row 12), ⌀1.5 mm sound hole to the side with a ⌀3 × 0.6 mm counterbore from outside. 1.4 mm of wall remains. Glue the module with the PCB hole against the wall (MEMS facing inward), with a ~0.8 mm foam ring around the hole as a seal, before inserting the grid. Solder wires directly, no pin headers. Wiring to the ESP32-S3: VDD → 3V3, GND → GND, L/R → GND, SD → GPIO8, WS → GPIO9, SCK → GPIO10 (about 9 cm, over the 74AHCT125 board). In WLED: AudioReactive, "Generic I2S", pins 8/9/10 (SD/WS/SCK).
- **TTP223 → ESP**: VCC → 3V3, GND → GND, I/O → GPIO12; in WLED button 0 on GPIO12, type "Pushbutton inverted". The BTE-487 module (14.7 × 11 mm) is glued smooth side to the wall, A/B jumpers unchanged.

## Assembly

Preview: `assembly_exploded.png` (layers in assembly order, with materials). `../render_assembly.py` also renders a step-by-step animation.

1. **Frames**: place the head on the body on 4 pins ⌀3 × 12 mm (4 mm holes in the bottom of the head and 8 mm in the top of the body's side walls, 2 per side) and glue (CA or epoxy). Wires between the segments go through the 12 × 6 mm pass-through in the middle of the head's bottom.
2. (optional) Glue the TTP223 into the pocket in the right body wall and the INMP441 into the pocket in the left body wall.
3. **Fronts**: insert both fronts from the back, face against the flange.
4. **Grids**: insert both; they press the front.
5. **LED plates**: stick the strip into the channels (18 segments), solder the jumpers between columns through the notches at the plate ends, and insert the plates behind the grids.
6. Data chain: controller → 74AHCT125N → 330 Ω resistor → first LED (right foot, bottom, looking at the front), then column by column to the left through body and feet; from the last column of the left foot (ends at the bottom) through the pass-through to the head (start: bottom-right LED of the head, then to the left), as in `ledmap.json`. Seen from the back, left and right are swapped. JST 3-pin connector between the segments. 1000 µF capacitor at the first LED. Bring 5 V power to both segments.
7. **Back covers**: 10 M3 heat-set inserts (4.2 × 6 mm holes) in the frame bosses (4 in the head, 6 in the body), M3 × 8 countersunk screws (DIN 7991).
8. **On the wall**: 4 keyholes (2 in each cover) for screws with heads up to 8 mm.

## Changing parameters

Everything is computed from the constants at the top of `creeper_model.py`: silhouette (`HEAD_G`, `BODY_G`, `FOOT_G`), depth, wall thickness, clearances, bosses (`BOSS_CELLS`), electronics (`PERF`, `ESP`), cable and TTP223. Run `python3 creeper_model.py`, then `python3 render_assembly.py`.

## Change 2026-12-06: insert bosses

In the previous version the insert bosses stuck into the frame and blocked sliding the front and dividers in from the back (the LED plate cut-outs were too small). Now the bosses stand in the flange band (outside the pixels) and merge into the frame wall over the full depth. Front, dividers and LED plate have cut-outs there with 0.2 mm clearance, hidden behind the flange. The cover has a tab at each screw that sits in a recess of the wall. Insertion collisions of every part checked in the model: 0 mm³.

## Change 2026-12-08: INMP441 microphone pocket

The body frame has a pocket for the INMP441 with a sound hole (see Electronics), and the cover ribs avoid that spot. Other parts unchanged. Insertion collisions checked in the model: 0 mm³.

## Change 2026-12-09: strip order from the right foot

The strip starts in the right foot (looking at the front) and runs in a serpentine to the left; the last strip of the left foot continues into the right strip of the head. New `ledmap.json` (mirror of the previous one); the `ledmap()` function in `creeper_model.py` computes this order. Geometry unchanged: wire notches are at both ends of every segment.
