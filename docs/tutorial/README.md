# Tutorial: how to build the Cripolampa lamps

[Polska wersja](README.pl.md)

![Both lamps in three animation frames](img/en/01_lamps.png)

This tutorial takes you from the STL files to a lamp on the wall. Both lamps are built the same way. They differ in shape, number of LEDs and LED order.

| | Creeper | Unicorn A80 |
|---|---|---|
| Size | 187 × 363 × 40 mm | 287 × 270 × 40 mm |
| LEDs | 148, in 18 pieces | 126, in 19 pieces |
| Halves | head (`head_*`) + body (`body_*`) | top (`top_*`) + bottom (`bottom_*`) |
| M3 inserts and screws | 10 | 12 |

**Order of work:** [files](#1-which-files-for-which-lamp) → [printing](#2-printing) → [inserts](#3-heat-set-inserts) → [firmware](#4-flashing-the-firmware) → [Wi-Fi](#5-connecting-to-wi-fi) → [animations](#6-uploading-animations-and-settings) → [LEDs and soldering](#7-led-strip-and-soldering) → [assembly](#8-assembly)

Flash the ESP **before soldering**. Once the case is closed, the USB port is out of reach and later changes go over Wi-Fi.

## 1. Which files for which lamp

The creeper is in [`creeper/model/`](../../creeper/model/) and the unicorn in [`unicorn/model_A80/`](../../unicorn/model_A80/). One lamp takes 12 STL files but only 10 prints, because each front is printed together with its lines. Every part fits a 256 × 256 mm bed.

| Part | Creeper (head / body) | Unicorn (top / bottom) | Filament |
|---|---|---|---|
| Frame | [head](../../creeper/model/head_frame_PETG_green.stl) / [body](../../creeper/model/body_frame_PETG_green.stl) | [top](../../unicorn/model_A80/top_frame_PETG_sakura_pink.stl) / [bottom](../../unicorn/model_A80/bottom_frame_PETG_sakura_pink.stl) | green / Sakura Pink PETG |
| **Front, colour 1** | [head](../../creeper/model/head_front_PETG_natural.stl) / [body](../../creeper/model/body_front_PETG_natural.stl) | [top](../../unicorn/model_A80/top_front_PETG_natural.stl) / [bottom](../../unicorn/model_A80/bottom_front_PETG_natural.stl) | natural PETG |
| **Front, colour 2 (lines)** | [head](../../creeper/model/head_front_lines_PETG_black.stl) / [body](../../creeper/model/body_front_lines_PETG_black.stl) | [top](../../unicorn/model_A80/top_front_lines_PETG_CF.stl) / [bottom](../../unicorn/model_A80/bottom_front_lines_PETG_CF.stl) | black PETG / PETG-CF |
| Dividers | [head](../../creeper/model/head_dividers_PETG_white.stl) / [body](../../creeper/model/body_dividers_PETG_white.stl) | [top](../../unicorn/model_A80/top_dividers_PETG_white.stl) / [bottom](../../unicorn/model_A80/bottom_dividers_PETG_white.stl) | white PETG |
| LED plate | [head](../../creeper/model/head_LED_plate_PETG_white.stl) / [body](../../creeper/model/body_LED_plate_PETG_white.stl) | [top](../../unicorn/model_A80/top_LED_plate_PETG_white.stl) / [bottom](../../unicorn/model_A80/bottom_LED_plate_PETG_white.stl) | white PETG |
| Back cover | [head](../../creeper/model/head_cover_PETG_green.stl) / [body](../../creeper/model/body_cover_PETG_green.stl) | [top](../../unicorn/model_A80/top_cover_PETG_sakura_pink.stl) / [bottom](../../unicorn/model_A80/bottom_cover_PETG_sakura_pink.stl) | green / Sakura Pink PETG |

The `.step` files with the same names are for editing, e.g. in Fusion 360. You do not need them for printing.

<details>
<summary><b>What to buy for one lamp</b></summary>

| Item | Creeper | Unicorn |
|---|---|---|
| WS2812B strip, **5 V**, 60 LEDs/m, IP30, 10 mm PCB | 2.5 m | 2.1 m |
| ESP32-S3 SuperMini, 4 MB flash | 1 | 1 |
| 74AHCT125N (DIP-14), 40 × 30 mm prototype board | 1 + 1 | 1 + 1 |
| 330 Ω resistor, 1000 µF / 10 V capacitor | 1 + 1 | 1 + 1 |
| 5 V 6 A power supply, 5.5/2.1 DC socket on a cable | 1 + 1 | 1 + 1 |
| M3 insert (outer ⌀ about 4.6 mm, length up to 5.7 mm) | 10 | 12 |
| M3 × 8 screw, countersunk (DIN 7991) | 10 | 12 |
| ⌀3 × 12 mm pin | 4 | 6 |
| Silicone wire: 22 AWG in 3 colours, 18 AWG for power | about 3 m per colour + 1 m | about 3 m per colour + 1 m |
| Optional: TTP223 touch sensor (about 15 × 11 mm), INMP441 microphone, passive buzzer | 1 each | 1 each |
| PETG for frames and covers | about 530 g | about 570 g |
| White PETG | about 470 g | about 495 g |
| Natural PETG | about 95 g | about 85 g |
| Black PETG or PETG-CF | a few grams | a few grams |

You also need CA or epoxy glue, a soldering iron, a multimeter and a USB-C cable **that carries data**. Prices are in [`bom/shopping_list.xlsx`](../../bom/shopping_list.xlsx), but take the quantities from this table: the spreadsheet is older than the final models.

</details>

## 2. Printing

Common settings: 0.4 mm nozzle, 0.2 mm layers, no supports. Dry the PETG first (65 °C, 4–6 h).

| Part | Orientation | Settings |
|---|---|---|
| Frame | as in the file (flange on the bed) | standard |
| **Front (2 colours)** | as in the file (face on the bed) | 100% infill, slow first layer |
| Dividers | as in the file | 3 walls, no infill |
| **LED plate** | **rotate by 180°, channels facing up** | 3 bottom and top layers, 15% infill |
| Cover | as in the file (wall side on the bed) | standard |

White PETG: nozzle 240 °C (first layer 245 °C), bed 75–80 °C, cooling 30–40%. On smooth PEI, use glue as a release layer.

### The two-colour front

![Two-colour printing](img/en/02_two_colour_print.png)

In Bambu Studio (OrcaSlicer is similar):

1. Add the filaments: **1 = natural PETG**, **2 = black PETG** (PETG-CF also works for the unicorn).
2. Select **both** files at once, e.g. `head_front_PETG_natural.stl` and `head_front_lines_PETG_black.stl`, and drag them onto the plate.
3. When asked whether to load them as a single object with multiple parts, answer **Yes**. The files share coordinates, so the lines land in the right place.
4. In the object list, assign filament 1 to the `…_natural` part and filament 2 to the `…_lines_…` part.
5. Set 100% infill, and 0.2 mm for both the layer height and the first layer.
6. Slice and check the preview. Black must appear **only on layers 1 and 2**. From layer 3 up everything must be natural.
7. Repeat for the other half of the front.

If the lines end up next to the plate, the files were loaded separately. Delete them and add them again together. PETG-CF wears out brass, so it needs a hardened steel nozzle. Plain black PETG does not.

## 3. Heat-set inserts

![M3 inserts](img/en/03_inserts.png)

Do this on the empty frames, before you put anything into them.

1. Lay the frame face down on the table. The ⌀4.2 mm holes are in the posts along the walls, 3 mm below the back edge.
2. Heat the iron to about 245 °C. An insert tip is best, but a regular conical tip will do.
3. Place the insert on the hole, narrow end first, and push it in straight with light pressure to about 90% of its depth.
4. Press the rest in with a flat, cold piece of metal until flush with the post, and hold for a few seconds.
5. When it has cooled, try an M3 screw. An insert that sticks out will stop the cover from closing.

## 4. Flashing the firmware

The lamps run [WLED](https://kno.wled.ge/). Both run version **16.0.1** on an ESP32-S3 SuperMini 4 MB, so start with that one. The newer 16.1.0 (24 December 2026) has security fixes but has not been tested with this project yet. It accepts settings changes only through the IP address or the local name, e.g. `creeper.local`.

> **Never connect USB and the 5 V power supply at the same time.** Current from the power supply can flow into your computer.

| | A: ready-made WLED | B: custom firmware |
|---|---|---|
| Difficulty | a few clicks in the browser | you build it in PlatformIO |
| Creeper | all animations from this repo | also explosion on loud sound, night mode, buzzer |
| Unicorn | presets 2, 3, 4 and 7 work | all presets work, including 5, 6 and 20 |

### A. Ready-made WLED from the browser

1. Connect only the ESP to the computer with a USB-C cable.
2. Open <https://install.wled.me> in Chrome or Edge on a computer.
3. Pick version 16.0.1 (or a newer stable one), click **Install** and select the ESP's port.
4. Agree to erase the memory and wait until it finishes.

If the port does not show up, hold **BOOT** on the board, press and release **RESET**, then release **BOOT**. Check the cable too, because many USB-C cables only charge.

### B. Custom firmware

You need Git, Node.js and [PlatformIO](https://platformio.org/). The `cripolampa` and `WLED` repositories must sit next to each other:

```bash
git clone https://github.com/3ehu/cripolampa.git
git clone https://github.com/wled/WLED.git
cd WLED
git checkout v16.0.1
cp -r ../cripolampa/firmware/usermods/creeper_explosion usermods/
cp ../cripolampa/firmware/platformio_override.ini .
npm ci
pio run -e creeper_s3 -t upload     # builds and flashes over USB
```

The same firmware works in both lamps. For later changes, build it with `pio run -e creeper_s3` and upload `build_output/firmware/creeper_s3.bin` over Wi-Fi: **Config → Security & Updates → Manual OTA Update**. If the lamp rejects the update, check that the computer is in the same subnet.

## 5. Connecting to Wi-Fi

1. Power the ESP, over USB for now.
2. On your phone, join the **WLED-AP** network, password `wled1234`.
3. Open <http://4.3.2.1>, then **Config → WiFi Setup**.
4. Pick your **2.4 GHz** home network (the ESP32-S3 does not support 5 GHz) and enter its password.
5. In the mDNS field enter `creeper` or `jednorozec` (Polish for unicorn, the name the upload script also sets). Change the WLED-AP password too, because the default one is the same everywhere.
6. Click **Save & Connect** and switch your phone back to the home network.
7. Open <http://creeper.local> or <http://jednorozec.local>.

If the `.local` address does not work, find the lamp in the WLED app or in your router's device list and use its IP address. If the password was wrong, the WLED-AP network appears again and you can correct it.

## 6. Uploading animations and settings

You need Python 3 and this repository on your computer. Run the commands in the main `cripolampa` folder. You can use the IP address instead of `creeper.local`.

### Creeper

```bash
curl -H "Content-Type: application/json" -d @creeper/wled_creeper/wled/cfg.json http://creeper.local/json/cfg
python creeper/wled_creeper/upload_wifi.py creeper.local
```

In Windows PowerShell the first command is:

```powershell
curl.exe -H "Content-Type: application/json" -d "@creeper/wled_creeper/wled/cfg.json" http://creeper.local/json/cfg
```

The first command sets 148 LEDs on GPIO4, a 4.5 A current limit and a 10 × 20 matrix. The second uploads the GIFs and presets and then starts the show. Do not upload `ledmap.json` to the creeper. The matrix settings already define the LED order.

If you have the sensors, set them up by hand:

- **Touch:** Config → LED & Hardware → Button 0: GPIO **12**, type **Pushbutton inverted**. Then Config → Time & Macros: short press **16** (next animation), double press **17** (on/off).
- **Microphone:** Config → Usermods → AudioReactive: **Generic I2S**, SD **8**, WS **9**, SCK **10**. Then unplug the power and plug it back in.
- **Night mode (firmware B only):** Config → Usermods → CreeperWybuch: set `night_preset` to **13**. The default preset 20 is not in the creeper package.

### Unicorn

```bash
python unicorn/animations_A80/upload.py jednorozec.local
```

The script first saves a copy of the current settings in `backup_before_upload/`. Then it uploads the LED maps, presets, touch and microphone settings, and sets a 1.5 A current limit. For a brighter lamp, raise the limit in Config → LED & Hardware, to at most 4.5 A with a 6 A power supply.

Preset names on both lamps are in Polish.

## 7. LED strip and soldering

### Wiring

![Wiring diagram](img/en/07_wiring.png)

- Solder the 74AHCT125N **without a socket** and trim its legs short. There is only about 9 mm of space behind the LED plate.
- Pin 1 must be connected to GND, otherwise the output may be off and the LEDs will stay dark.
- Place the capacitor close to the first LED.
- The strip must be a **5 V** one. A 12 V strip does not fit this circuit.

### Strip layout

Both drawings show the plate **from the LED side**, exactly as it lies on the table while you solder.

![Creeper: strip layout](img/en/04_led_creeper.png)

![Unicorn: strip layout](img/en/05_led_unicorn.png)

For the unicorn, follow this drawing and not the older `unicorn/out_A80/unicorn_A80_strip.png`. The order in the older one does not match the LED map uploaded to the lamp.

### Step by step

1. Cut the strip into the pieces listed in the drawing. Cut only on the cut lines.
2. Lay the pieces in the channels without gluing. The arrows on the strip must point as in the drawing, alternating between neighbouring columns.
3. The groove across the plate marks the middle cut line. Align the strip to it, then stick it down. The pads at the ends must sit above the notches in the plate.
4. Solder the bridges in the order of the numbers in the blue circles.

![Soldering a bridge](img/en/06_soldering_bridge.png)

5. Bring 5 V and GND to both places marked with red circles. Connect data to LED 0 as well.
6. In the creeper, leave the wire between LEDs 83 and 84 open or on a JST connector. You will join it through the slot once the plates are in. Check first that the plug fits the 12 × 6 mm opening.

Measure longer bridges on the plate, e.g. from the unicorn's leg to its head, and add about 1 cm.

### Test before assembly

1. Check with a multimeter that 5 V and GND are not shorted.
2. **Unplug USB** and switch on the 5 V power supply.
3. Creeper: start preset **15 Test tasmy** (strip test). The light must travel in order from the right foot to the head.
4. Unicorn: start preset **3 Prosty jednorozec** (simple unicorn). The colours must match [this picture](../../unicorn/out_A80/unicorn_A80_day_on.png).

| Symptom | What to check |
|---|---|
| Nothing lights up but WLED works | data wire on DIN, not DOUT; 5 V at the first LED; chip pin 1 on GND |
| Lights up only to a certain point | the bridge after the last working LED and the arrow direction on the next piece |
| The picture is scrambled | order and direction of the pieces against the drawing |
| Red and green are swapped | Config → LED & Hardware → Color Order |
| The lamp restarts in bright scenes | power supply, wire thickness, current limit in WLED |

## 8. Assembly

All layers go in **from the back** of the frame, in the order of the numbers.

| Creeper | Unicorn |
|---|---|
| ![Creeper: assembly order](img/en/08_assembly_creeper.png) | ![Unicorn: assembly order](img/en/09_assembly_unicorn.png) |

1. **Glue the frames.** Insert the ⌀3 × 12 mm pins (creeper 4, unicorn 6), add CA or epoxy glue and join the halves on a flat table. Wait until the glue sets.
2. **Glue in the sensors** (if you have them) before you insert the front. Their places are in the drawing below.
   - TTP223: smooth side against the right wall, in the pocket behind the embossed ring.
   - INMP441: the hole in the board against the hole in the wall, with a foam ring of about 0.8 mm. In the creeper this is the left wall of the body, in the unicorn the bottom of the middle leg.
3. **Insert the fronts**, black grid towards the frame flange.
4. **Insert the dividers.** They press the front into place.
5. **Insert the LED plate**, LEDs towards the dividers. In the unicorn, insert both halves together, because the strip joins them. In the creeper, pull the wires through the slot in the bottom of the head, then connect LED 83 to 84 and the head power.
6. **Prepare the cover with the electronics** (creeper body or unicorn bottom). Glue the ESP and the 74AHCT125N board into their pockets, components towards the cover. Use hot glue or double-sided tape.
7. **Bring in the power cable** through the 6.4 mm hole from below: between the feet in the creeper, in the front leg in the unicorn. Fix it with a zip tie on the two posts in the cover.
8. **Do a final test** before you close the covers: all LEDs, touch, microphone and Wi-Fi.
9. **Screw on the covers** with M3 × 8 screws. Lay the wires in the gaps between the ribs. If a cover does not sit flat, do not force it. Find out what is blocking it.
10. **Hang the lamp** on 4 screws with heads up to 8 mm, using the keyholes in the covers.

![Places for the sensors and electronics](img/en/10_electronics_placement.png)

The touch sensor calibrates itself at power-on, so do not touch the wall with the ring at that moment.

---

More details: [creeper](../../creeper/model/README.md), [unicorn](../../unicorn/model_A80/README.md), [creeper animations](../../creeper/animations/README.md), [firmware](../../firmware/README.md). The drawings come from [`figures.py`](figures.py) and [`relabel_en.py`](relabel_en.py).

A fan project, not affiliated with Mojang or Microsoft.
