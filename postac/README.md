# Cripolampa: earlier "whole figure" wall variant (black frame)

> This is the earlier creeper variant. The current model is in `model_creeper/` (`creeper_model.py`).

Lamp 187 x 363 x 40 mm. Pixel grid 16.7 mm (60 LED/m strip):
head 8 x 8, body 6 x 12 (one column narrower on each side), feet 3 x 3 sticking out to the sides.
148 WS2812B LEDs in vertical columns. The front is fully transparent; only the frame is black (10 mm outline),
and it also separates the head from the body.

## Files (out/)
- `cripolampa_postac_zlozenie.step`: full assembly for Fusion 360.
- `glowa_*` (head) and `tulow_stopy_*` (body with feet) (.stl/.step): two segments, each fits a 256 mm bed.
- `ledmap.json`: LED map for WLED (10 x 20 matrix, -1 = no pixel).
- `../cripolampa_postac.py`: parametric CadQuery model (BODY_G, FOOT_G, FOOT_ROWS, GRID, DEPTH...).

## Parts per segment
| Part | Material |
|---|---|
| rama_czarna (frame) | black PETG/PLA, print flange down, no supports |
| front_PETG_natural + front_czarne_linie | one two-colour object: 1.6 mm natural PETG + fine 0.8 mm pixel grid in the black frame filament, inlaid 0.4 mm into the face (front printed face down, 100% infill) |
| przegrody_biale (dividers) | white PLA/PETG, 24 mm (LED to diffuser distance) |
| plyta_LED (LED plate) | white PLA, 10.6 mm channels for vertical strips |
| pokrywa_tylna (back cover) | any colour; ribs press the LED plate |

## Assembly
1. The head sits on the body walls: 4 pins 3 mm + glue (CA or epoxy). Wires pass through a hole in the bottom of the head.
2. Into each segment from the back: front, dividers, LED plate with strips, back cover (M3 inserts, M3x8 countersunk screws).
3. Controller on standoffs in the body cover. The power cable enters from below between the feet (6.4 mm), button in the right body wall (7 mm).
4. Data chain (changed 2026-12-09, looking at the front): controller -> body with feet (columns from the right, start at the bottom of the right foot, vertical serpentine) -> from the last column of the left foot to the head (start bottom right, serpentine to the left); as in ledmap.json.
5. 5 V 6 A supply, WLED current limit about 4 A, power brought to both segments.
6. On the wall: 4 keyholes (2 in the head and 2 in the body) for screws with heads up to 8 mm, or double-sided tape.
