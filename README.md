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

| Creeper (whole figure, 148 LEDs) | Unicorn A80 (126 LEDs) |
|---|---|
| ![creeper](creeper/model/assembly_exploded.png) | ![unicorn](unicorn/render_A80_front.png) |

**Build tutorial with diagrams:** [English](docs/tutorial/README.md) · [Polski](docs/tutorial/README.pl.md)

## What's inside

| Folder | Contents |
|---|---|
| `creeper/` | **Creeper lamp**, whole figure, 187 x 363 x 40 mm, 2 segments (head + body). |
| `creeper/model/` | Current model: STL (print orientation) + STEP (for Fusion 360), assembly STEP, `ledmap.json`, assembly README. |
| `creeper/creeper_model.py` | Parametric CadQuery model of the current creeper. |
| `creeper/animations/` | Animation generator (`creeper_animations.py`), GIFs for WLED, previews (`preview/`). |
| `creeper/wled_creeper/` | Ready WLED package (presets, GIFs, 2D gaps) + scripts to build a LittleFS image or upload over Wi-Fi. |
| `unicorn/` | **Unicorn lamp A80**, 287 x 270 x 40 mm, 2 segments. |
| `unicorn/model_A80/` | STL + STEP, assembly STEP, `ledmap.json`, assembly README. |
| `unicorn/animations_A80/` | WLED presets, segments, ledmaps, scripts to upload config/presets. |
| `unicorn/out_A80/` | Pixel grid, strip layout and day/night renders of the A80 silhouette (from `unicorn.py`). |
| `firmware/` | WLED usermod `creeper_explosion` (explosion on loud sound, night mode, buzzer, effects). |
| `docs/tutorial/` | Step-by-step build tutorial in English and Polish: files, two-colour printing, inserts, LED soldering, firmware, Wi-Fi, assembly. |
| `electronics_extras/`, `led_plate_previews/` | Microphone/touch sensor placement, LED plate previews. |
| `bom/` | Bill of materials with approximate prices in PLN. |

## Names that stay in Polish

Files and folders use English names. A few names are stored on the lamps themselves, so they stay in Polish:
WLED preset, segment and effect names (e.g. *Magiczna iskra* = magic spark, *Wybuch* = explosion,
*Oddychanie* = breathing), the GIF file names in `creeper/animations/wled_gif/` and `creeper/wled_creeper/wled/`
(presets point to them by name), and the `CreeperWybuch` usermod config key. Renaming them would break
configs already saved on a lamp.

## Hardware (per lamp)

- WS2812B strip 5 V, 60 LED/m, IP30, 10 mm PCB
- ESP32-S3 SuperMini (4 MB), 74AHCT125 level shifter, 330 Ω + 1000 µF
- 5 V 6 A power supply, WLED current limit about 4.5 A
- INMP441 I2S microphone (sound effects), optional passive buzzer, 7 mm push button
- PETG: natural (diffuser front), black/coloured (frame, cover), white (dividers, LED plate)
- M3 heat-set inserts + M3x8 countersunk screws

Full list: `bom/shopping_list.xlsx` (spreadsheet in Polish, prices in PLN). Assembly steps:
`creeper/model/README.md` and `unicorn/model_A80/README.md`.

## Software

```bash
pip install -r requirements.txt
python creeper/creeper_model.py         # regenerate creeper STL/STEP
python unicorn/unicorn_A80_model.py     # regenerate unicorn STL/STEP
python creeper/animations/creeper_animations.py
```

Firmware build: see [`firmware/README.md`](firmware/README.md).
Upload scripts take the lamp address as an argument, or read it from `lamps.env`
(copy `lamps.env.example`). No Wi-Fi passwords, addresses or prebuilt binaries are stored in this repo.

## License

- **3D models, renders, images, animations and docs** (`*.stl`, `*.step`, `*.png`, `*.gif`, `*.mp4`, `*.md`, `*.xlsx`):
  [CC BY 4.0](LICENSES/CC-BY-4.0.txt)
- **Python scripts and JSON configs**: [MIT](LICENSES/MIT.txt)
- **WLED usermod** (`firmware/`): [EUPL-1.2](LICENSES/EUPL-1.2.txt), same as WLED

See [LICENSE](LICENSE). The licenses cover only the author's own work; they grant no rights
to Mojang/Microsoft trademarks or characters (including the creeper figure).
The usermod must stay EUPL-1.2 because it is compiled into WLED, which is EUPL-1.2.

