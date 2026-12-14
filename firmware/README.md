# Firmware: WLED usermod `creeper_wybuch`

One usermod for both lamps (creeper and unicorn A80). It needs WLED with the
**AudioReactive** usermod and an I2S microphone (INMP441).

What it adds:
- **Explosion on loud sound**: when the volume stays above a threshold for `hold_ms`,
  it plays the explosion preset, then returns to the previous preset or playlist.
- **Night mode** with its own preset, threshold and hours, an optional **buzzer** (hiss),
  and an auto-off timeout.
- Sound-reactive 2D effects: *Creeper Rytm*, *Creeper Blends*, *Creeper Tecza*,
  *Jednorozec Blends*, *Magiczna iskra*, *Wolny oddech*.
- Everything is set in WLED: **Config → Usermods → CreeperWybuch**.

## Build (PlatformIO)

Tested with WLED 16.0.1 on ESP32-S3 SuperMini (4 MB flash).

```bash
git clone https://github.com/wled/WLED.git && cd WLED
git checkout v16.0.1           # or the version you want to try
cp -r ../cripolampa/firmware/usermods/creeper_wybuch usermods/
cp ../cripolampa/firmware/platformio_override.ini .
npm ci && pio run -e creeper_s3
# result: build_output/firmware/creeper_s3.bin  (flash it, or upload via OTA)
```

Wi-Fi: do **not** put passwords in the code. WLED opens the `WLED-AP` access point
on first boot, and you set Wi-Fi in the web UI. If you really want them compiled in,
see `my_config.example.h`, and never publish such a `.bin`.

## License

WLED is licensed under **EUPL-1.2** (Christian Schwinne and WLED contributors).
This usermod is compiled into WLED and is released under **EUPL-1.2** as well
(`../LICENSES/EUPL-1.2.txt`). Prebuilt binaries are intentionally not included.

---

**PL:** Usermod WLED dla obu lamp (wybuch przy głośnym dźwięku, tryb nocny, brzęczyk,
efekty reagujące na dźwięk). Zbuduj WLED z tym usermodem według instrukcji powyżej.
Hasła Wi-Fi ustawiasz w interfejsie WLED, nie w kodzie. Licencja: EUPL-1.2, tak jak WLED.
