# Unicorn A80: 3D model for printing

Wall lamp 287 × 270 × 40 mm, 16 × 15 pixel grid at 16.7 mm, 126 WS2812B LEDs (60 LED/m strip, 10 mm PCB, IP30) in 19 vertical segments, exactly as in `data.json` and the drawings in `out_A80/`. Same construction as the creeper (`creeper/`).

The lamp does not fit on a 256 mm bed in one piece, so every part is split into **gora** (top: head with neck) and **dol** (bottom: body, legs, tail). The split follows the pixel boundary between rows 7 and 8 (with two 10 mm steps at the neck and under the head), so LED spacing does not change and the strip runs across the split without a break. The largest part is 237 × 137 × 40 mm.

## Files

- `unicorn_A80_assembly.step`: full coloured assembly, for Fusion 360.
- `top_*` and `bottom_*` (.step and .stl): individual parts. STLs are oriented for printing (front face down, frame flange down, back cover wall side down), except the LED plates: rotate them 180° in the slicer so the strip channels face up.
- `ledmap.json`: LED map for WLED (16 × 15 matrix, physical order: columns from the left, first one top to bottom, serpentine).
- `_parts.json`: part dimensions and volumes, positions of pins and bosses.
- `../unicorn_A80_model.py`: parametric CadQuery model. `../render_A80.py`: renders.

## Parts (each ×2: top and bottom)

| Part | Material | Notes |
|---|---|---|
| `rama_PETG_sakura_pink` (frame) | PETG Sakura Pink | 10 mm outline, 2 mm flange covers fields without LEDs; print flange down, no supports |
| `front_PETG_natural` + `front_linie_PETG_CF` (front + grid lines) | natural PETG + black PETG-CF | one two-colour object (same coordinates): 1.6 mm front, 0.8 mm pixel grid inlaid 0.4 mm into the face; face down, 100% infill |
| `przegrody_PETG_biale` (dividers) | white PETG | 24 mm grid (LED to diffuser distance), 1.2 mm walls |
| `plyta_LED_PETG_biala` (LED plate) | white PETG | 10.6 × 0.6 mm channels for the strip, 7 mm wire notches at both ends of every segment: they start 2.5 mm below the strip from the cut line (solder pads sit above the notch) and are open to the plate edge; 1 × 1 mm groove across the plate on the middle cut line of the strip (to position segments); 0.4 mm clearance around the edge |
| `pokrywa_PETG_sakura_pink` (back cover) | PETG Sakura Pink | ribs press the LED plate (with gaps for wires), countersunk screws |

Approximate filament (from STL volumes): PETG Sakura Pink ~570 g, natural PETG ~85 g, PETG-CF a few grams, white PETG ~495 g. Frames and covers print largely as solid walls, so real usage will be somewhat lower.

**White PETG (dividers and LED plate)**: nozzle 240 °C (first layer 245 °C), bed 75–80 °C (textured PEI; on smooth PEI use glue as a release agent so PETG doesn't tear the coating), cooling 30–40 % (up to 60 % on bridges), walls up to ~150 mm/s. Dividers: edge down, 3 perimeters (1.2 mm wall = 3 × 0.4), no infill or supports. LED plate: channels up, 3 bottom and top layers, 15 % infill. Dry the filament (65 °C, 4–6 h), because wet PETG strings between the grid walls; if it strings, lower the temperature by 5 °C.

## Electronics

- **ESP32-S3 SuperMini** and a **40 × 30 mm perfboard with 74AHCT125N (DIP-14)** sit in pockets on the inside of the bottom back cover (middle of the body), located by their corners. Fix with hot glue or double-sided tape.
- There are 7 mm between the LED plate and the cover, and the board pocket adds 2 mm, about 9 mm in total. **Solder the 74AHCT125N directly to the board (no socket)**, trim the pins short, components facing the cover. It will not fit with a socket.
- Flash WLED before assembly. Later updates go over Wi-Fi (OTA), because USB-C is not accessible from outside.
- **Power**: 6.4 mm hole in the bottom of the front leg (columns 9-10), cable with an inline 5.5/2.1 DC socket (as in the creeper), strain-relieved with a cable tie on two posts in the cover. An 8 mm panel socket will not fit, because its nut is larger than the 7 mm of free space behind the LED plate.
- **TTP223 (optional)**: 16 × 11.5 × 3.6 mm pocket from the inside in the right wall of the body (under the head). 1.4 mm of PETG remains, and touch works through it. An embossed ring on the outside of the wall shows where to touch. Glue the 15 × 11 mm module pad-side to the wall before inserting the grid. Without a TTP223 the pocket stays empty and does no harm.
- **INMP441 (optional, I2S microphone for WLED audio effects)**: 14.5 × 14.5 × 3.6 mm pocket from the inside in the bottom of the middle leg (column 7), ⌀1.5 mm sound hole downward with a ⌀3 × 0.6 mm counterbore from outside. 1.4 mm of wall remains. Glue the module with the PCB hole against the wall (MEMS facing inward), with a ~0.8 mm foam ring around the hole as a seal, before inserting the grid. Solder wires directly, no pin headers. Wiring to the ESP32-S3: VDD → 3V3, GND → GND, L/R → GND, SD → GPIO8, WS → GPIO9, SCK → GPIO10 (about 7 cm). In WLED: AudioReactive, "Generic I2S", pins 8/9/10 (SD/WS/SCK).
- **TTP223 → ESP**: VCC → 3V3, GND → GND, I/O → GPIO12; in WLED button 0 on GPIO12, type "Pushbutton inverted". The BTE-487 module (14.7 × 11 mm) is glued smooth side to the wall, A/B jumpers unchanged.

## Assembly

Preview: `assembly_exploded.png` (layers in assembly order, with materials). `../render_assembly.py` generates it and a step-by-step animation.

1. **Frames**: glue top and bottom together (CA or epoxy) on 6 pins ⌀3 × 12 mm (3.1 × 7 mm holes in each half, 3 in the left and 3 in the right wall at the split).
2. (optional) Glue the TTP223 into the pocket in the right body wall and the INMP441 into the pocket in the bottom of the middle leg.
3. **Fronts**: insert both front halves from the back, face against the flange. The black line on the split belongs to the bottom half, so the seam falls on a grid line.
4. **Grids**: insert both halves; they press the front.
5. **LED plate**: lay both halves side by side on the table, stick the strip into the channels (segments cross the split without cutting), solder the jumpers between columns through the notches at the plate ends, and insert the whole thing behind the grids.
6. Data chain: controller → 74AHCT125N → 330 Ω resistor → first LED (left tail column, from the top), then column by column to the right, as in `ledmap.json`. 1000 µF capacitor at the first LED. Bring 5 V power to the start and the end of the strip.
7. **Back covers**: 12 M3 heat-set inserts (4.2 × 6 mm holes) in the frame bosses (5 in the top, 7 in the bottom), M3 × 8 countersunk screws (DIN 7991).
8. **On the wall**: 4 keyholes (2 in each cover, at the same height) for screws with heads up to 8 mm.

## Change 2026-12-06: insert bosses

In the first version the insert bosses stood inside the frame and blocked sliding the front, dividers and LED plate in from the back. Now they stand in the flange band (outside the pixels) and merge into the frame wall over the full depth. Front, dividers and LED plate have cut-outs there with 0.2 mm clearance, hidden behind the flange, so they are not visible from the front. The cover has a tab at each screw that sits in a recess of the wall. Insertion collisions of every part checked in the model: 0 mm³.

## Changing parameters

Everything is computed from `ART` (the silhouette) and the constants at the top of `unicorn_A80_model.py`: depth, wall thickness, clearances, boss positions (`BOSS_CELLS`), electronics (`PERF`, `ESP`), cable and TTP223. Run `python3 unicorn_A80_model.py`, then `python3 render_A80.py`.

## Change 2026-12-08: INMP441 microphone pocket

The bottom frame has a pocket for the INMP441 with a sound hole (see Electronics), and the cover ribs avoid that spot. Other parts unchanged. Insertion collisions checked in the model: 0 mm³.
