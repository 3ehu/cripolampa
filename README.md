# Cripolampa: pixel LED wall lamps (creeper and unicorn)

> **NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**
> Cripolampa is a non-commercial, fan-made hobby project. It contains no files, textures,
> code, music or sounds from the game. "Minecraft" and "Creeper" are trademarks of Mojang
> Synergies AB / Microsoft and are used here only to describe the inspiration.
> The creeper look is Mojang's character: the open licenses below do **not** give you any
> rights to it. Mojang's usage guidelines limit selling items based on their characters,
> so check them before you sell a creeper lamp. The unicorn and all code are free to use.

3D-printable pixel-art wall lamps driven by WS2812B LEDs, an ESP32-S3 and
[WLED](https://github.com/wled/WLED), with sound-reactive effects (INMP441 microphone).

| Creeper (whole figure, 148 LEDs) | Unicorn A80 (126 LEDs) | Small creeper head "S" (64 LEDs) |
|---|---|---|
| ![creeper](postac/model_creeper/montaz_rozstrzelony.png) | ![unicorn](jednorozec/render_A80_przod.png) | ![S](render_przod.png) |

## What's inside

| Folder | Contents |
|---|---|
| `postac/` | **Creeper lamp**, whole figure, 187 x 363 x 40 mm, 2 segments (head + body). |
| `postac/model_creeper/` | Current model: STL (print orientation) + STEP (for Fusion 360), assembly STEP, `ledmap.json`, assembly README. |
| `postac/creeper_model.py` | Parametric CadQuery model of the current creeper. |
| `postac/animacje/` | Animation generator (`animacje_creeper.py`), GIFs for WLED, previews (`podglad/`). |
| `postac/wled_postac/` | Ready WLED package (presets, GIFs, 2D gaps) + scripts to build a LittleFS image or upload over Wi-Fi. |
| `postac/out/`, `postac/cripolampa_postac.py` | Earlier creeper variant (black frame), kept for reference. |
| `jednorozec/` | **Unicorn lamp A80**, 287 x 270 x 40 mm, 2 segments. |
| `jednorozec/model_A80/` | STL + STEP, assembly STEP, `ledmap.json`, assembly README. |
| `jednorozec/animacje_A80/` | WLED presets, segments, ledmaps, scripts to upload config/presets. |
| `jednorozec/out_A`, `out_B`, `out_A80` | Design studies (pixel grids, day/night renders). |
| `cripolampa.py`, `out_S/` | Small creeper head lamp "S" (143 mm) / "L" (285 mm), see `out_S/README.md`. |
| `firmware/` | WLED usermod `creeper_wybuch` (explosion on loud sound, night mode, buzzer, effects). |
| `elektronika_dodatki/`, `podglad_plyty/` | Microphone/touch sensor placement, LED plate previews. |
| `zakupy/` | Bill of materials with approximate prices in PLN. |

## Polish file names

The project started in Polish, so file and folder names stayed Polish (scripts depend on them).
A short glossary: *postac* = figure (creeper), *jednorozec* = unicorn, *glowa* = head, *tulow* = body,
*stopy* = feet, *gora / dol* = top / bottom, *rama* = frame, *przegrody* = dividers, *plyta LED* = LED plate,
*pokrywa* = back cover, *linie* = grid lines, *zlozenie* = assembly, *animacje* = animations,
*podglad* = preview, *kadry* = frames, *wybuch* = explosion, *zakupy* = shopping list, *wgraj* = upload,
*przygotuj* = prepare.
WLED preset, segment and effect names (e.g. *Magiczna iskra* = magic spark, *Wolny oddech* = slow breath)
are also kept in Polish, because the upload scripts and saved presets refer to them by name.

## Hardware (per lamp)

- WS2812B strip 5 V, 60 LED/m, IP30, 10 mm PCB
- ESP32-S3 SuperMini (4 MB), 74AHCT125 level shifter, 330 Ω + 1000 µF
- 5 V 6 A power supply, WLED current limit about 4.5 A
- INMP441 I2S microphone (sound effects), optional passive buzzer, 7 mm push button
- PETG: natural (diffuser front), black/coloured (frame, cover), white (dividers, LED plate)
- M3 heat-set inserts + M3x8 countersunk screws

Full list: `zakupy/lista_zakupow_lampy.xlsx` (spreadsheet in Polish, prices in PLN). Assembly steps:
`postac/model_creeper/README.md` and `jednorozec/model_A80/README.md`.

## Software

```bash
pip install -r requirements.txt
python postac/creeper_model.py            # regenerate creeper STL/STEP
python jednorozec/jednorozec_A80_model.py # regenerate unicorn STL/STEP
python postac/animacje/animacje_creeper.py
```

Firmware build: see [`firmware/README.md`](firmware/README.md).
Upload scripts take the lamp address as an argument, or read it from `lampy.env`
(copy `lampy.env.example`). No Wi-Fi passwords, addresses or prebuilt binaries are stored in this repo.

## License

- **3D models, renders, images, animations and docs** (`*.stl`, `*.step`, `*.png`, `*.gif`, `*.mp4`, `*.md`, `*.xlsx`):
  [CC BY 4.0](LICENSES/CC-BY-4.0.txt)
- **Python scripts and JSON configs**: [MIT](LICENSES/MIT.txt)
- **WLED usermod** (`firmware/`): [EUPL-1.2](LICENSES/EUPL-1.2.txt), same as WLED

See [LICENSE](LICENSE). The licenses cover only the author's own work; they grant no rights
to Mojang/Microsoft trademarks or characters (including the creeper figure).
The usermod must stay EUPL-1.2 because it is compiled into WLED, which is EUPL-1.2.

