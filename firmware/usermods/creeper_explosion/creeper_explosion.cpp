// SPDX-License-Identifier: EUPL-1.2
// Part of Cripolampa (fan-made, not affiliated with Mojang/Microsoft). WLED usermod, see firmware/README.md.
#include "wled.h"

/*
 * Creeper: explosion on loud sound (Cripolampa, 2026-12-09)
 *
 * Reads the sound level from AudioReactive (volumeRaw, 0-255, no AGC). When the level stays
 * >= "threshold" for "hold_ms", it starts the explosion preset, and after "duration_ms" it returns to
 * whatever was playing before (preset or playlist). It does nothing when the lamp is off,
 * in presets from the "skip" list, and for "cooldown_s" after the previous explosion.
 * Everything is set in Config -> Usermods -> CreeperWybuch.
 */

// ---------------------------------------------------------------------------------------------
// Effect "Creeper Rytm" (rhythm): the whole figure reacts to sound (for the 10 x 20 Cripolampa matrix).
// Volume brightens the body and mixes palette colours, every beat (samplePeak) sends a wave from
// the feet through the body to the head and flashes a foot (alternating L/R), eyes glow with volume.
// Sliders: Speed = sensitivity, Intensity = how many palette colours, Custom1 = wave strength, Custom2 = eyes.
static bool cr_face(int x, int y, bool &eye) {
  eye = (y == 2 || y == 3) && (x == 2 || x == 3 || x == 6 || x == 7);
  bool mouth = (y == 4 && (x == 4 || x == 5)) || ((y == 5 || y == 6) && x >= 3 && x <= 6) ||
               (y == 7 && (x == 3 || x == 6));
  return eye || mouth;
}

static void mode_creeper_rytm(void) {
  if (!strip.isMatrix || !SEGMENT.is2D()) { SEGMENT.fill(SEGCOLOR(0)); return; }
  const int cols = SEG_W, rows = SEG_H;
  float vol = 0; bool peak = false; float major = 0;
  um_data_t *um_data;
  if (UsermodManager::getUMData(&um_data, USERMOD_ID_AUDIOREACTIVE) && um_data) {
    vol   = *(float*)um_data->u_data[0];
    peak  = *(uint8_t*)um_data->u_data[3];
    major = *(float*)um_data->u_data[4];
  }
  float v = constrain(vol * (0.25f + SEGMENT.speed / 128.0f) / 255.0f, 0.0f, 1.0f);

  // state: step = time of the last beat, aux0 = which foot, aux1 = smoothed volume*1000
  if (SEGENV.call == 0) { SEGENV.step = 0; SEGENV.aux0 = 0; SEGENV.aux1 = 0; }
  float vs = SEGENV.aux1 / 1000.0f;
  vs = (v > vs) ? v : vs * 0.92f + v * 0.08f;           // fast attack, slow decay
  SEGENV.aux1 = vs * 1000;
  if (peak && strip.now - SEGENV.step > 180) { SEGENV.step = strip.now; SEGENV.aux0 ^= 1; }
  float dt = (strip.now - SEGENV.step) / 1000.0f;

  const uint32_t greens[3] = {RGBW32(60, 220, 40, 0), RGBW32(120, 240, 80, 0), RGBW32(30, 140, 20, 0)};
  uint8_t hueShift = strip.now / 40 + (uint8_t)constrain(major / 40.0f, 0.0f, 255.0f);
  for (int y = 0; y < rows; y++) for (int x = 0; x < cols; x++) {
    bool eye; bool face = cr_face(x, y, eye);
    uint32_t base = greens[(x * 7 + y * 13 + (x * y) % 5) % 3];
    if (face && !eye) { SEGMENT.setPixelColorXY(x, y, RGBW32(0, 25 + 40 * vs, 0, 0)); continue; }
    if (eye) {
      uint32_t glow = color_blend(RGBW32(160, 255, 130, 0), ColorFromPalette(SEGPALETTE, hueShift + 128, 255, LINEARBLEND),
                                  SEGMENT.intensity / 2);
      float g = vs * vs * SEGMENT.custom2 / 255.0f;
      SEGMENT.setPixelColorXY(x, y, color_blend(RGBW32(0, 10, 0, 0), glow, (uint8_t)(255 * g)));
      continue;
    }
    // palette colours mixed with green by volume
    uint32_t pal = ColorFromPalette(SEGPALETTE, hueShift + y * 10 + x * 4, 255, LINEARBLEND);
    uint32_t c = color_blend(base, pal, (uint8_t)(SEGMENT.intensity * vs));
    // body brightness
    float k = 0.30f + 0.70f * vs;
    // wave from feet to head after a beat
    float front = (rows - 1) - dt * 28.0f;
    float w = expf(-((y - front) * (y - front)) / 2.0f) * (1.0f - fminf(dt / 0.9f, 1.0f)) * SEGMENT.custom1 / 255.0f;
    // alternating foot
    bool footL = (y >= rows - 3 && x <= 2), footR = (y >= rows - 3 && x >= cols - 3);
    if ((SEGENV.aux0 && footL) || (!SEGENV.aux0 && footR)) w = fmaxf(w, expf(-dt / 0.25f));
    c = color_fade(c, (uint8_t)(255 * fminf(k, 1.0f)), true);
    c = color_blend(c, RGBW32(230, 255, 200, 0), (uint8_t)(255 * fminf(w, 1.0f)));
    SEGMENT.setPixelColorXY(x, y, c);
  }
}
static const char _data_FX_MODE_CREEPER_RYTM[] PROGMEM =
  "Creeper Rytm@Czulosc,Kolory,Fala,Oczy;;!;2v;sx=128,ix=140,c1=200,c2=220,pal=11";
// ---------------------------------------------------------------------------------------------

// Effect "Creeper Tecza" (rainbow): a rainbow flows through the body and feet (faster and brighter with loud music),
// on every beat sparks of random colours flash in the head, the eyes change colour with every beat.
// Sliders: Speed = sensitivity, Intensity = how many sparks, Custom1 = rainbow speed, Custom2 = eye brightness.
static uint32_t hsv32(uint8_t h, uint8_t sat, uint8_t val) { CRGB c = CHSV(h, sat, val); return RGBW32(c.r, c.g, c.b, 0); }

static void mode_creeper_tecza(void) {
  if (!strip.isMatrix || !SEGMENT.is2D()) { SEGMENT.fill(SEGCOLOR(0)); return; }
  const int cols = SEG_W, rows = SEG_H, headRows = 8;
  if (!SEGENV.allocateData(cols * headRows * 2)) { SEGMENT.fill(SEGCOLOR(0)); return; }
  uint8_t *spark = SEGENV.data, *sparkHue = SEGENV.data + cols * headRows;
  float vol = 0; bool peak = false;
  um_data_t *um_data;
  if (UsermodManager::getUMData(&um_data, USERMOD_ID_AUDIOREACTIVE) && um_data) {
    vol  = *(float*)um_data->u_data[0];
    peak = *(uint8_t*)um_data->u_data[3];
  }
  float v = constrain(vol * (0.25f + SEGMENT.speed / 128.0f) / 255.0f, 0.0f, 1.0f);
  // aux1 = smoothed volume*1000, aux0 = eye colour, step = beat time, call==0: reset
  if (SEGENV.call == 0) { memset(SEGENV.data, 0, cols * headRows * 2); SEGENV.aux0 = 0; SEGENV.aux1 = 0; SEGENV.step = 0; }
  float vs = SEGENV.aux1 / 1000.0f;
  vs = (v > vs) ? v : vs * 0.92f + v * 0.08f;
  SEGENV.aux1 = vs * 1000;
  bool beat = peak && strip.now - SEGENV.step > 150;
  if (beat) {
    SEGENV.step = strip.now;
    SEGENV.aux0 = (SEGENV.aux0 + 60 + hw_random8(120)) & 0xFF;     // eyes: a clearly different colour
    uint8_t hue = hw_random8();
    int n = 2 + (SEGMENT.intensity * cols * headRows) / 700;        // how many sparks per beat
    for (int i = 0; i < n; i++) {
      int idx = hw_random16(cols * headRows);
      spark[idx] = 255; sparkHue[idx] = hue + hw_random8(50);
    }
  }
  float eyeK = fmaxf(expf(-(float)(strip.now - SEGENV.step) / 300.0f), vs * vs) * SEGMENT.custom2 / 255.0f;
  // rainbow speed: always moves, faster with loud music
  static uint16_t rainbowPos = 0;
  rainbowPos += 1 + (uint16_t)((SEGMENT.custom1 / 32) * (1.0f + 4.0f * vs));
  const uint32_t greens[3] = {RGBW32(60, 220, 40, 0), RGBW32(120, 240, 80, 0), RGBW32(30, 140, 20, 0)};

  for (int y = 0; y < rows; y++) for (int x = 0; x < cols; x++) {
    if (y >= headRows) {                                            // body + feet: rainbow
      uint8_t hue = (rainbowPos >> 2) - y * 14 + x * 5;
      uint8_t val = 90 + (uint8_t)(165 * vs);
      SEGMENT.setPixelColorXY(x, y, hsv32(hue, 255, val));
      continue;
    }
    bool eye; bool face = cr_face(x, y, eye);
    int i = y * cols + x;
    if (eye) {
      uint32_t c = hsv32(SEGENV.aux0, 255, 255);
      SEGMENT.setPixelColorXY(x, y, color_blend(RGBW32(0, 10, 0, 0), c, (uint8_t)(255 * fminf(eyeK, 1.0f))));
      continue;
    }
    if (face) { SEGMENT.setPixelColorXY(x, y, RGBW32(0, 20, 0, 0)); continue; }
    uint32_t base = color_fade(greens[(x * 7 + y * 13 + (x * y) % 5) % 3], 90 + (uint8_t)(80 * vs), true);
    uint32_t sc = hsv32(sparkHue[i], 220, 255);
    SEGMENT.setPixelColorXY(x, y, color_blend(base, sc, spark[i]));
    spark[i] = (spark[i] * 7) / 8;                                  // spark fades
  }
}
static const char _data_FX_MODE_CREEPER_TECZA[] PROGMEM =
  "Creeper Tecza@Czulosc,Iskry,Tempo teczy,Oczy;;;2v;sx=128,ix=140,c1=128,c2=255";
// ---------------------------------------------------------------------------------------------

// Effect "Creeper Blends": smooth blending of palette colours like WLED "Blends" over the whole body,
// speed and brightness grow with volume; the creeper face stays visible: dark mouth, eyes flash
// a palette colour on every beat. Sliders: Speed = sensitivity, Intensity = blend smoothness,
// Custom1 = shift speed, Custom2 = eye brightness.
static bool cr_blendFoot = false;
static void mode_creeper_blends(void) {
  if (!strip.isMatrix || !SEGMENT.is2D()) { SEGMENT.fill(SEGCOLOR(0)); return; }
  const int cols = SEG_W, rows = SEG_H, n = cols * rows;
  if (!SEGENV.allocateData(n * sizeof(uint32_t))) { SEGMENT.fill(SEGCOLOR(0)); return; }
  uint32_t *px = reinterpret_cast<uint32_t*>(SEGENV.data);
  float vol = 0; bool peak = false;
  um_data_t *um_data;
  if (UsermodManager::getUMData(&um_data, USERMOD_ID_AUDIOREACTIVE) && um_data) {
    vol  = *(float*)um_data->u_data[0];
    peak = *(uint8_t*)um_data->u_data[3];
  }
  float v = constrain(vol * (0.25f + SEGMENT.speed / 128.0f) / 255.0f, 0.0f, 1.0f);
  if (SEGENV.call == 0) { memset(px, 0, n * sizeof(uint32_t)); SEGENV.aux0 = 0; SEGENV.aux1 = 0; SEGENV.step = 0; }
  float vs = SEGENV.aux1 / 1000.0f;
  vs = (v > vs) ? v : vs * 0.92f + v * 0.08f;
  SEGENV.aux1 = vs * 1000;
  if (peak && strip.now - SEGENV.step > 180) {
    SEGENV.step = strip.now; SEGENV.aux0 = (SEGENV.aux0 + 40 + hw_random8(80)) & 0xFF;
    cr_blendFoot = !cr_blendFoot;                   // alternating foot
  }
  float eyeK = fmaxf(expf(-(float)(strip.now - SEGENV.step) / 300.0f), vs * vs) * SEGMENT.custom2 / 255.0f;
  float dt = (float)(strip.now - SEGENV.step) / 1000.0f;   // wave from feet to head after a beat (as in Creeper Rytm)
  float waveK = SEGMENT.custom3 / 31.0f;
  bool footSide = cr_blendFoot;

  static uint32_t shiftAcc = 0;                     // palette shift, faster with loud music
  shiftAcc += 4 + (uint32_t)((SEGMENT.custom1 / 8 + 1) * (1.0f + 5.0f * vs));
  uint8_t shift = shiftAcc >> 6;
  uint8_t blendSpeed = map(SEGMENT.intensity, 0, 255, 10, 128);
  uint8_t val = 80 + (uint8_t)(175 * vs);

  for (int y = 0; y < rows; y++) for (int x = 0; x < cols; x++) {
    int i = y * cols + x;
    uint32_t target = ColorFromPalette(SEGPALETTE, shift + quadwave8((i + 1) * 16 / 3) + y * 3, 255, LINEARBLEND);
    px[i] = color_blend(px[i], target, blendSpeed);
    bool eye; bool face = cr_face(x, y, eye);
    if (eye) {
      uint32_t c = ColorFromPalette(SEGPALETTE, SEGENV.aux0, 255, LINEARBLEND);
      c = color_blend(c, RGBW32(255, 255, 255, 0), 60);
      SEGMENT.setPixelColorXY(x, y, color_blend(RGBW32(0, 0, 0, 0), c, (uint8_t)(255 * fminf(eyeK, 1.0f))));
      continue;
    }
    if (face) { SEGMENT.setPixelColorXY(x, y, RGBW32(0, 0, 0, 0)); continue; }
    float front = (rows - 1) - dt * 28.0f;
    float w = expf(-((y - front) * (y - front)) / 2.0f) * (1.0f - fminf(dt / 0.9f, 1.0f)) * waveK;
    bool footL = (y >= rows - 3 && x <= 2), footR = (y >= rows - 3 && x >= cols - 3);
    if ((footSide && footL) || (!footSide && footR)) w = fmaxf(w, expf(-dt / 0.25f) * waveK);
    uint32_t c = color_fade(px[i], val, true);
    SEGMENT.setPixelColorXY(x, y, color_blend(c, RGBW32(230, 255, 230, 0), (uint8_t)(255 * fminf(w, 1.0f))));
  }
}
static const char _data_FX_MODE_CREEPER_BLENDS[] PROGMEM =
  "Creeper Blends@Czulosc,Mieszanie,Tempo,Oczy,Fala;;!;2v;sx=128,ix=128,c1=96,c2=0,c3=28,pal=11";

// Effect "Wolny oddech" (slow breath; v16, unicorn falling asleep): smooth colour 2 -> colour 1 -> colour 2
// along a sine. Built-in Breathe/Fade does not go slower than ~6.5 s per cycle; here Speed sets the period
// from 20 s (Speed 0) to 3 s (Speed 255). Intensity = phase shift (e.g. the eye in a different rhythm than the body).
static void mode_wolny_oddech(void) {
  const uint32_t period = 3000 + (uint32_t)(255 - SEGMENT.speed) * 67;   // ms
  const uint32_t t = (strip.now + (uint32_t)SEGMENT.intensity * period / 256) % period;
  const uint16_t ang = (uint32_t)t * 65536UL / period;                   // 0..65535 = full turn
  const uint8_t lum = (uint8_t)((32768 - cos16_t(ang)) * 255L / 65535L); // 0 -> 255 -> 0
  for (unsigned i = 0; i < SEGLEN; i++)
    SEGMENT.setPixelColor(i, color_blend(SEGCOLOR(1), SEGMENT.color_from_palette(i, true, false, 0), lum));
}
static const char _data_FX_MODE_WOLNY_ODDECH[] PROGMEM = "Wolny oddech@Tempo,Faza;!,!;!;01;sx=160,ix=0";

// Effect "Jednorozec Blends" (unicorn A80, 2026-12-12): same idea as "Creeper Blends", but on a
// 1D strip. Needs a 126-LED segment on map ledmap3 (columns from the left, each top to bottom), because
// it computes pixel positions from the A80 drawing below. Smooth palette blending, speed and brightness grow
// with volume, on every beat a bright wave runs from the hooves to the horn, and the hooves flash in alternating pairs
// (near / far). Eye always off. Sliders: Speed = sensitivity, Intensity = blend smoothness,
// Custom1 = shift speed, Custom3 = wave strength.
static const char *const JR_ART[15] = {
  ".............h..", "............hH..", "........RO.WH...", ".......ROYWWWW..", "......ROYGWWEWW.",
  "......OYGBWWWWWW", ".....ROYGWWWWWWN", ".....OYGBWWWSSS.", ".RO.ROYGWWWW....", "ROY..YGBWWWW....",
  "OYG.WWWWWWWWS...", "YGBWWWWWWWWWS...", "GBV.SWWSSSWWS...", "BV..WW.s.WW.s...", "V...FF.f.FF.f..."};
static bool jr_foot = false;
static void mode_jednorozec_blends(void) {
  static uint8_t jrRow[126], jrCol[126]; static char jrCh[126]; static bool jrInit = false;
  if (!jrInit) {
    int k = 0;
    for (int c = 0; c < 16; c++) for (int r = 0; r < 15; r++)
      if (JR_ART[r][c] != '.' && k < 126) { jrRow[k] = r; jrCol[k] = c; jrCh[k] = JR_ART[r][c]; k++; }
    jrInit = true;
  }
  const int n = SEGLEN;
  if (n != 126) { SEGMENT.fill(SEGCOLOR(0)); return; }
  if (!SEGENV.allocateData(n * sizeof(uint32_t))) { SEGMENT.fill(SEGCOLOR(0)); return; }
  uint32_t *px = reinterpret_cast<uint32_t*>(SEGENV.data);
  float vol = 0; bool peak = false;
  um_data_t *um_data;
  if (UsermodManager::getUMData(&um_data, USERMOD_ID_AUDIOREACTIVE) && um_data) {
    vol  = *(float*)um_data->u_data[0];
    peak = *(uint8_t*)um_data->u_data[3];
  }
  float v = constrain(vol * (0.25f + SEGMENT.speed / 128.0f) / 255.0f, 0.0f, 1.0f);
  if (SEGENV.call == 0) { memset(px, 0, n * sizeof(uint32_t)); SEGENV.aux1 = 0; SEGENV.step = 0; }
  float vs = SEGENV.aux1 / 1000.0f;
  vs = (v > vs) ? v : vs * 0.92f + v * 0.08f;
  SEGENV.aux1 = vs * 1000;
  if (peak && strip.now - SEGENV.step > 180) { SEGENV.step = strip.now; jr_foot = !jr_foot; }
  float dt = (float)(strip.now - SEGENV.step) / 1000.0f;
  float waveK = SEGMENT.custom3 / 31.0f;

  static uint32_t shiftAcc = 0;
  shiftAcc += 4 + (uint32_t)((SEGMENT.custom1 / 8 + 1) * (1.0f + 5.0f * vs));
  uint8_t shift = shiftAcc >> 6;
  uint8_t blendSpeed = map(SEGMENT.intensity, 0, 255, 10, 128);
  uint8_t val = 80 + (uint8_t)(175 * vs);
  const float rows = 15.0f;

  for (int k = 0; k < n; k++) {
    int y = jrRow[k], x = jrCol[k];
    if (jrCh[k] == 'E') { SEGMENT.setPixelColor(k, BLACK); continue; }      // eye off
    int i = y * 16 + x;
    uint32_t target = ColorFromPalette(SEGPALETTE, shift + quadwave8((i + 1) * 16 / 3) + y * 3, 255, LINEARBLEND);
    px[k] = color_blend(px[k], target, blendSpeed);
    float front = (rows - 1) - dt * 21.0f;                                   // from hooves to horn
    float w = expf(-((y - front) * (y - front)) / 2.0f) * (1.0f - fminf(dt / 0.9f, 1.0f)) * waveK;
    bool near = jrCh[k] == 'F', far = jrCh[k] == 'f';
    if ((jr_foot && near) || (!jr_foot && far)) w = fmaxf(w, expf(-dt / 0.25f) * waveK);
    uint32_t c = color_fade(px[k], val, true);
    SEGMENT.setPixelColor(k, color_blend(c, RGBW32(255, 245, 250, 0), (uint8_t)(255 * fminf(w, 1.0f))));
  }
}
static const char _data_FX_MODE_JEDNOROZEC_BLENDS[] PROGMEM =
  "Jednorozec Blends@Czulosc,Mieszanie,Tempo,,Fala;;!;1v;sx=128,ix=128,c1=96,c3=28,pal=11";

// Effect "Magiczna iskra" (magic spark; unicorn v20, 2026-12-13): an OVERLAY on any image. The horn flashes, then
// a wave with sparkles in its tail spreads from it across the whole body. Outside the wave it draws black, so the segment
// must lie above the image (higher id, 0-126) with blend mode Screen (bm=10); then the image below stays.
// Works on ledmap2 (colour groups) and ledmap3 (columns). Eye skipped. Colour 1 = wave, colour 2 = sparkles.
// Sliders: Speed = how often (9 s ... 2.5 s), Intensity = how many sparkles.
static void mode_magiczna_iskra(void) {
  static uint8_t ord[2][126]; static uint8_t dist8[2][126]; static char chr[2][126]; static bool init = false;
  if (!init) {                                                   // dist8 = distance from the horn * 10
    const char *groups = "ROYGBVhHWSsFfNE";                      // group order as in ledmap2
    for (int m = 0; m < 2; m++) {
      int k = 0;
      for (int g = 0; g < (m == 0 ? 15 : 1); g++)
        for (int c = 0; c < 16; c++) for (int r = 0; r < 15; r++) {
          char ch = JR_ART[r][c];
          if (ch == '.' || k >= 126 || (m == 0 && ch != groups[g])) continue;
          float dx = c - 12.5f, dy = r - 0.5f;
          chr[m][k] = ch; dist8[m][k] = (uint8_t)(sqrtf(dx * dx + dy * dy) * 10.0f);
          ord[m][k] = r * 16 + c; k++;
        }
    }
    init = true;
  }
  if (SEGLEN != 126 || (currentLedmap != 2 && currentLedmap != 3)) { SEGMENT.fill(BLACK); return; }
  const int m = currentLedmap == 2 ? 0 : 1;
  const uint32_t period = 9000 - (uint32_t)SEGMENT.speed * 6500 / 255;
  const float t = (float)(strip.now % period) / 1000.0f;
  const float front = (t - 0.45f) * 11.0f;                       // pixels from the horn, across the body in about 1.7 s
  const uint32_t tick = strip.now / 70;
  for (int k = 0; k < 126; k++) {
    if (chr[m][k] == 'E') { SEGMENT.setPixelColor(k, BLACK); continue; }
    const float d = dist8[m][k] / 10.0f;
    const bool horn = chr[m][k] == 'h' || chr[m][k] == 'H';
    float w = 0.0f;
    if (horn) w = t < 0.45f ? (t / 0.45f) * (t / 0.45f) : expf(-(t - 0.45f) / 0.5f);       // horn flash
    else if (front > 0.0f) {
      float x = d - front;
      w = x > 0.0f ? expf(-x * x * 1.6f) : expf(x / 1.3f);       // sharp front, soft tail
    }
    uint32_t c = color_fade(SEGCOLOR(0), (uint8_t)(255.0f * fminf(w, 1.0f)), true);
    const float behind = front - d;
    if (!horn && behind > 1.5f && behind < 9.0f) {               // sparkles behind the wave, thinning out
      uint32_t h = (uint32_t)(ord[m][k] + 1) * 2654435761UL ^ tick * 40503UL; h ^= h >> 13; h *= 1274126177UL; h ^= h >> 16;
      if ((h & 1023) < (uint32_t)(SEGMENT.intensity * 0.45f * (1.0f - behind / 9.0f))) c = SEGCOLOR(1);
    }
    SEGMENT.setPixelColor(k, c);
  }
}
static const char _data_FX_MODE_MAGICZNA_ISKRA[] PROGMEM =
  "Magiczna iskra@Czestosc,Iskierki;Fala,Iskierki;!;1;sx=180,ix=128";
// ---------------------------------------------------------------------------------------------

// button interrupt: WLED reads buttons only every ~250 ms when the LED strip is refreshed constantly,
// so a short touch could be missed. The interrupt remembers every edge.
static volatile uint32_t cr_rise = 0, cr_fall = 0;
static volatile unsigned long cr_riseAt = 0;
static int8_t cr_btnPin = -1;
static void IRAM_ATTR cr_btnIsr() {
  if (digitalRead(cr_btnPin)) { cr_rise++; cr_riseAt = millis(); } else cr_fall++;
}

class CreeperWybuch : public Usermod {
  private:
    bool enabled = true;
    uint8_t threshold = 255;          // 0-255
    uint16_t holdMs = 65000;             // how long the level must stay above the threshold
    uint8_t explodePreset = 1;        // "Wybuch" (explosion) preset
    uint16_t durationMs = 9000;       // explosion animation length
    uint16_t cooldownS = 20;          // pause between explosions
    String skip = "1";    // presets where it does not explode (falling asleep, off, test)

    unsigned long overSince = 0;
    unsigned long explodedAt = 0;
    bool exploding = false;
    int16_t returnTo = -1;
    uint8_t lastLevel = 0, maxLevel = 0;

    // night lock: in the start-end window the button and loud sound only start the night preset
    bool nightOn = true;
    uint16_t nightStart = 21 * 60, nightEnd = 7 * 60;   // minutes from midnight (local time from NTP)
    uint8_t nightPreset = 20;                          // "Zasypianie 15 min" (fall asleep, nightlight 15 min)
    uint8_t nightThreshold = 180;                      // volume that wakes the lamp at night
    uint16_t nightHoldMs = 120;
    unsigned long nightOverSince = 0, lastNightTrig = 0;
    bool btnPrev = false;
    bool devMode = false;                              // test mode: night lock off
    unsigned long devSince = 0;
    static const unsigned long DEV_MS = 3UL * 3600UL * 1000UL;   // switches itself off after 3 h

    bool isNight() {
      if (devMode && millis() - devSince > DEV_MS) devMode = false;
      if (!nightOn || devMode || localTime < 1700000000) return false;    // no valid time: no lock
      uint16_t m = hour(localTime) * 60 + minute(localTime);
      return nightStart > nightEnd ? (m >= nightStart || m < nightEnd) : (m >= nightStart && m < nightEnd);
    }
    void startNight() {
      lastNightTrig = millis();
      exploding = false; returnTo = -1;
      applyPreset(nightPreset, CALL_MODE_BUTTON_PRESET);
    }
    static String hm(uint16_t m) { char b[6]; snprintf(b, 6, "%02u:%02u", m / 60, m % 60); return String(b); }
    static uint16_t parseHm(const String &t, uint16_t def) {
      int c = t.indexOf(':'); if (c < 1) return def;
      int h = t.substring(0, c).toInt(), mi = t.substring(c + 1).toInt();
      return (h >= 0 && h < 24 && mi >= 0 && mi < 60) ? h * 60 + mi : def;
    }

    static const char _name[];

    // ---- buzzer (GPIO13): quiet beeps on hiss and explosion, silent at night ----
    bool bzOn = true;
    int8_t bzPin = 13;
    bool bzActive = false;            // true = active buzzer (has its own oscillator) -> only short ticks
    uint8_t bzVolume = 55;            // 0-100 (square curve, 100 = 50% PWM = loudest)
    uint8_t hissPreset = 4;           // "Syczenie" (hiss) preset (3 s loop)
    String quiet = "11,18";       // music modes: explosion from them without buzzer sound
    bool quietExpl = false;
    bool bzReady = false;
    uint8_t bzCh = 255;
    struct Ev { uint16_t t, d, f0, f1; uint8_t v; };   // start [ms], duration [ms], frequency from-to, volume 0-100
    Ev ev[24]; uint8_t evN = 0;
    uint16_t evLoop = 0;              // 0 = once, >0 = loop [ms]
    bool flashPrev = false;
    uint8_t watch = 0;                // 0 none, 1 explosion, 2 hiss: sound triggered by what is shown on the LEDs
    int16_t wBase = 255; bool wArmed = true; unsigned long wTick = 0, suppressUntil = 0;
    unsigned long evStart = 0;
    bool evPlaying = false;
    int lastPs = -2;
    uint32_t curF = 0; uint16_t curDuty = 0;
    unsigned long bzLastOn = 0;       // when the buzzer last played (the microphone hears it)

    bool oldActiveHw = false; int8_t bzPinHw = -1;
    void bzSetup() {
      if (!bzOn || bzPin < 0 || bzReady) return;
      if (!PinManager::allocatePin(bzPin, true, PinOwner::UM_Unspecified)) { bzOn = false; return; }
      if (bzActive) { pinMode(bzPin, OUTPUT); digitalWrite(bzPin, LOW); bzReady = true; oldActiveHw = true; bzPinHw = bzPin; return; }
      bzCh = PinManager::allocateLedc(1);
      if (bzCh == 255) { PinManager::deallocatePin(bzPin, PinOwner::UM_Unspecified); bzOn = false; return; }
      ledcSetup(bzCh, 2000, 10);
      ledcAttachPin(bzPin, bzCh);
      ledcWrite(bzCh, 0);
      bzReady = true; oldActiveHw = false; bzPinHw = bzPin;
    }
    void bzTeardown() {
      if (!bzReady) return;
      if (oldActiveHw) { digitalWrite(bzPinHw, LOW); }
      else { ledcWrite(bzCh, 0); ledcDetachPin(bzPinHw); PinManager::deallocateLedc(bzCh, 1); bzCh = 255; }
      pinMode(bzPinHw, INPUT);
      PinManager::deallocatePin(bzPinHw, PinOwner::UM_Unspecified);
      bzReady = false; watch = 0; evPlaying = false;
    }
    void bzOut(uint32_t f, uint8_t v) {               // v = 0 -> silence
      if (!bzReady) return;
      if (v) bzLastOn = millis();
      if (bzActive) { digitalWrite(bzPin, v ? HIGH : LOW); return; }
      uint32_t pv = (uint32_t)v * bzVolume;             // 0..10000
      uint16_t duty = v ? max<uint32_t>(1, pv * pv / 10000UL * 512UL / 10000UL) : 0;   // max 50% (no overflow)
      if (v && f != curF) { ledcChangeFrequency(bzCh, f, 10); curF = f; curDuty = 0xFFFF; }
      if (duty != curDuty) { ledcWrite(bzCh, duty); curDuty = duty; }
    }
    void add(uint16_t t, uint16_t d, uint16_t f0, uint16_t f1, uint8_t v) {
      if (evN < 24) ev[evN++] = {t, d, f0, f1, v};
    }
    void soundBum() {                                 // BOOM + crackle, from the moment of the white flash
      evN = 0; evLoop = 0;
      add(0, 500, 3600, 900, 100);
      for (int i = 0; i < 7; i++)
        add(300 + i * 210 + (i * 37) % 90, 14, 1500 + (i * 271) % 900, 1400 + (i * 271) % 900, 80 - i * 6);
      evStart = millis(); evPlaying = true;
    }
    void soundChirp(uint8_t lvl) {                    // single beep per flash (lvl 0-255)
      evN = 0; evLoop = 0;
      uint16_t f = 1900 + lvl * 6;
      add(0, 90, f, f + 400, 70 + lvl * 30 / 255);
      evStart = millis(); evPlaying = true;
    }
    void soundExplosion() { if (exploding && quietExpl) { bzStop(); return; } watch = 1; wBase = 255; wArmed = false; flashPrev = false; suppressUntil = millis() + 300; }
    void soundHiss()      { watch = 2; wBase = 255; wArmed = false; flashPrev = false; suppressUntil = millis() + 300; }
    void soundTest() {
      evN = 0; evLoop = 0;
      add(0, 60, 1500, 1500, 80); add(120, 60, 2500, 2500, 80);
      evStart = millis(); evPlaying = true;
    }
    void bzStop() { evPlaying = false; watch = 0; bzOut(0, 0); }
    bool explSoundBusy() { return watch == 1; }
  public:
    void onStateChange(uint8_t mode) override {       // reloading the same preset also plays
      noteActivity(mode);                              // v19: auto-off counter
      if (!bzReady || bri == 0 || isNight()) return;
      if (currentPreset == explodePreset && !explSoundBusy()) { soundExplosion(); lastPs = currentPreset; }
      else if (currentPreset == hissPreset && watch != 2) { soundHiss(); lastPs = currentPreset; }
    }
  private:
    void bzLoop() {
      if (!bzReady) return;
      int ps = (bri == 0) ? -1 : currentPreset;
      if (ps != lastPs) {
        lastPs = ps;
        if (isNight() || bri == 0) bzStop();
        else if (ps == explodePreset) soundExplosion();
        else if (ps == hissPreset) soundHiss();
        else if (watch || evPlaying) bzStop();
      }
      if (!evPlaying && !watch) return;
      if (isNight() || bri == 0) { bzStop(); return; }
      if (watch) {                                     // watch the LEDs: flash = beep, white flash = BOOM
        Segment &sg = strip.getSegment(0);
        uint32_t a = sg.getPixelColorXY(2, 2), b = sg.getPixelColorXY(5, 12);
        auto mn = [](uint32_t c) { return (int16_t)min(R(c), min(G(c), B(c))); };
        int16_t w = mn(b);                              // "whiteness" of the body
        bool fl = mn(a) > 190 && w > 190;               // whole creeper white (eyes too)
        unsigned long nw = millis();
        if (w < wBase) wBase = w;
        if (nw - wTick > 100) { wTick = nw; if (wBase < 250) wBase += 2; }
        if (watch == 1 && fl && !flashPrev && nw > suppressUntil) {
          soundBum(); suppressUntil = nw + 3500;        // after that the fire is bright - no beeps
        } else if (nw > suppressUntil && !fl) {
          if (wArmed && w > wBase + 45) { soundChirp(constrain(w - wBase, 0, 255)); wArmed = false; }
          else if (!wArmed && w < wBase + 20) wArmed = true;
        }
        flashPrev = fl;
        if (!evPlaying) { bzOut(0, 0); return; }
      }
      uint32_t e = millis() - evStart;
      if (evLoop) e %= evLoop;
      else if (evN && e > (uint32_t)ev[evN - 1].t + ev[evN - 1].d + 50) { evPlaying = false; bzOut(0, 0); if (!watch) bzStop(); return; }
      for (uint8_t i = 0; i < evN; i++) {
        if (bzActive) {                               // active: a series of short ticks, length ~ volume
          if (e >= ev[i].t && e < (uint32_t)ev[i].t + ev[i].d) {
            uint32_t on = 2 + (uint32_t)ev[i].v * bzVolume / 300;   // ~2-7 ms
            bzOut(1, ((e - ev[i].t) % 45) < on ? 1 : 0);
            return;
          }
          continue;
        }
        uint16_t d = ev[i].d;
        if (e >= ev[i].t && e < (uint32_t)ev[i].t + d) {
          float u = (float)(e - ev[i].t) / ev[i].d;
          bzOut(ev[i].f0 + (int32_t)(ev[i].f1 - ev[i].f0) * u, ev[i].v);
          return;
        }
      }
      bzOut(0, 0);
    }

    static bool inList(const String &l, int p) {
      if (p <= 0) return false;
      int start = 0;
      while (start < (int)l.length()) {
        int comma = l.indexOf(',', start);
        if (comma < 0) comma = l.length();
        if (l.substring(start, comma).toInt() == p) return true;
        start = comma + 1;
      }
      return false;
    }
    bool inSkip(int p) { return inList(skip, p); }

  public:
    void setup() override {
      strip.addEffect(255, &mode_creeper_rytm, _data_FX_MODE_CREEPER_RYTM);
      strip.addEffect(255, &mode_creeper_tecza, _data_FX_MODE_CREEPER_TECZA);
      strip.addEffect(255, &mode_creeper_blends, _data_FX_MODE_CREEPER_BLENDS);
      strip.addEffect(255, &mode_wolny_oddech, _data_FX_MODE_WOLNY_ODDECH);
      strip.addEffect(255, &mode_jednorozec_blends, _data_FX_MODE_JEDNOROZEC_BLENDS);
      strip.addEffect(255, &mode_magiczna_iskra, _data_FX_MODE_MAGICZNA_ISKRA);
      bzSetup();
    }

    // ---- unicorn v19: auto-off after timeout_min without interaction (all day, like creeper v20) ----
    // Interaction: button, power on, change from UI/API (preset, brightness...), explosion. These do NOT reset the counter:
    // automatic playlist transitions and nightlight progress. After the timeout the lamp dims smoothly over 60 s
    // and turns off; interaction during that stops the dimming and restores brightness. After turning on again the brightness
    // is as before the fade. timeout_min = 0 disables the feature.
    uint16_t timeoutMin = 60;
    unsigned long lastActivity = 0, dimStart = 0;
    bool dimming = false, selfChange = false;
    uint8_t dimFrom = 0, dimLast = 0;
    void restoreFromDim() {
      if (!dimming) return;
      dimming = false;
      if (bri == dimLast && bri > 0) { selfChange = true; bri = dimFrom; stateUpdated(CALL_MODE_DIRECT_CHANGE); selfChange = false; }
    }
    void noteActivity(uint8_t mode) {
      if (selfChange) return;
      if (mode == CALL_MODE_NIGHTLIGHT || mode == CALL_MODE_INIT || mode == CALL_MODE_WS_SEND) return;
      if (currentPlaylist >= 0 && mode == CALL_MODE_DIRECT_CHANGE) return;     // automatic playlist transition
      lastActivity = millis();
      restoreFromDim();
    }
    void buttonActivity() { lastActivity = millis(); restoreFromDim(); }
    void autoOffLoop() {
      unsigned long now = millis();
      if (timeoutMin == 0 || bri == 0 || lastActivity == 0) { lastActivity = now; dimming = false; return; }
      if (!dimming) {
        if (now - lastActivity < (unsigned long)timeoutMin * 60000UL) return;
        dimming = true; dimStart = now; dimFrom = dimLast = bri;
      }
      unsigned long t = now - dimStart;
      uint8_t nb = t >= 60000UL ? 0 : (uint8_t)((uint32_t)dimFrom * (60000UL - t) / 60000UL);
      if (nb == dimLast && nb > 0) return;
      selfChange = true;
      if (nb == 0) {                                                // end: turn off, remember the brightness from before
        exploding = false; returnTo = -1;
        bri = 0; stateUpdated(CALL_MODE_DIRECT_CHANGE);
        briLast = dimFrom; dimming = false; lastActivity = now;
      } else {
        bri = nb; dimLast = nb; stateUpdated(CALL_MODE_DIRECT_CHANGE);
      }
      selfChange = false;
    }

    void loop() override {
      btnLoop();
      bzLoop();
      autoOffLoop();
      if (!enabled || strip.isUpdating()) return;
      unsigned long now = millis();

      if (exploding && currentPreset > 0 && currentPreset != explodePreset && now - explodedAt > 1500) { exploding = false; returnTo = -1; }   // someone changed the preset
      if (exploding) {
        if (now - explodedAt >= durationMs) {
          exploding = false;
          if (returnTo > 0) applyPreset(returnTo, CALL_MODE_BUTTON_PRESET);
          returnTo = -1;
        }
        return;
      }

      um_data_t *um_data;
      if (!UsermodManager::getUMData(&um_data, USERMOD_ID_AUDIOREACTIVE) || !um_data) return;
      int16_t raw = *(int16_t*)um_data->u_data[1];
      lastLevel = constrain(raw, 0, 255);
      if (lastLevel > maxLevel) maxLevel = lastLevel;
      if (bzLastOn && now - bzLastOn < 600) { overSince = 0; nightOverSince = 0; return; }   // our own buzzer is not loud sound

      if (isNight()) {                                             // night: no explosions
        overSince = 0;
        if (lastLevel < nightThreshold) { nightOverSince = 0; return; }
        if (!nightOverSince) { nightOverSince = now; return; }
        if (now - nightOverSince < nightHoldMs) return;
        nightOverSince = 0;
        if (now - lastNightTrig < 5000) return;
        if (bri > 0 && currentPreset == nightPreset) return;       // already falling asleep
        startNight();
        return;
      }

      if (lastLevel < threshold) { overSince = 0; return; }
      if (!overSince) { overSince = now; return; }
      if (now - overSince < holdMs) return;
      overSince = 0;

      if (bri == 0) return;                                        // lamp is off
      if (explodedAt && now - explodedAt < (unsigned long)cooldownS * 1000UL) return;
      int cur = currentPlaylist >= 0 ? currentPlaylist : currentPreset;
      if (inSkip(cur) || inSkip(currentPreset)) return;

      returnTo = cur;
      quietExpl = inList(quiet, cur) || inList(quiet, currentPreset);
      explodedAt = now;
      exploding = true;
      applyPreset(explodePreset, CALL_MODE_BUTTON_PRESET);
      if (bzReady && !isNight()) { soundExplosion(); lastPs = explodePreset; }
    }

    // day: own button handling, so touch works immediately (no waiting for a double click)
    // short = next animation (preset 16) right after release, second touch within 350 ms = off,
    // hold = brightness up/down (direction changes with every hold)
    unsigned long dPress = 0, dLastShort = 0, dLastStep = 0;
    bool dLong = false, dLastWasOn = false; int8_t dDir = 1;
    uint32_t seenRise = 0, seenFall = 0;
    bool readBtn() {                                   // button state + edges from the interrupt
      bool p = cr_btnPin >= 0 ? digitalRead(cr_btnPin) : isButtonPressed(0);
      uint32_t r = cr_rise, f = cr_fall;
      bool missedTap = !btnPrev && !p && r != seenRise && f != seenFall;   // whole touch between reads
      seenRise = r; seenFall = f;
      if ((p && !btnPrev) || missedTap) buttonActivity();          // v19: auto-off counter
      if (missedTap) { btnPrev = true; dPress = cr_riseAt; dLong = false; return false; }  // fake a press -> release now
      return p;
    }
    void dayButton() {
      bool p = readBtn();
      unsigned long now = millis();
      if (p && !btnPrev) { dPress = now; dLong = false; }
      // unicorn v18 (like creeper v19): holding >= 1 s toggles on/off right after 1 s;
      // releasing after a hold does not count as a touch
      if (p && btnPrev && !dLong && dPress && now - dPress >= 1000) {
        dLong = true;
        exploding = false; returnTo = -1;
        toggleOnOff(); stateUpdated(CALL_MODE_BUTTON);
        dLastShort = 0; dLastWasOn = false;
      }
      if (!p && btnPrev && dLong) { dLong = false; btnPrev = p; return; }
      if (!p && btnPrev) {
        if (now - dLastShort < 350 && dLastWasOn) {           // double touch while on: off
          exploding = false; returnTo = -1;
          if (bri) { toggleOnOff(); stateUpdated(CALL_MODE_BUTTON); }
          dLastWasOn = false; dLastShort = 0;
        } else if (now - dLastShort < 350) {                       // second touch after power on: ignore
          dLastShort = 0;
        } else {                                                   // short touch: next animation right away
          dLastWasOn = bri > 0;
          exploding = false; returnTo = -1;                        // stop the explosion, don't return to the previous one
          applyPreset(16, CALL_MODE_BUTTON_PRESET);
          dLastShort = now;
        }
      }
      btnPrev = p;
    }
    void nightButton() {
      bool p = readBtn();
      bool edge = p && !btnPrev;
      if (!p && btnPrev && dPress && millis() - dPress < 400 && !edgeSeen) edge = true;   // caught only by the interrupt
      if (p && !btnPrev) edgeSeen = true;
      if (!p) edgeSeen = false;
      if (edge && millis() - lastNightTrig > 1000) {
        if (bri > 0) {                                             // on -> touch turns off
          lastNightTrig = millis();
          exploding = false; returnTo = -1;
          toggleOnOff(); stateUpdated(CALL_MODE_BUTTON);
        } else startNight();                                       // off -> falling asleep
      }
      btnPrev = p;
    }
    bool edgeSeen = false;
    void btnLoop() {
      if (!enabled || buttons.empty() || buttons[0].pin < 0) return;
      if (cr_btnPin != buttons[0].pin) {                          // attach the interrupt to the button pin from the settings
        if (cr_btnPin >= 0) detachInterrupt(digitalPinToInterrupt(cr_btnPin));
        cr_btnPin = buttons[0].pin;
        attachInterrupt(digitalPinToInterrupt(cr_btnPin), cr_btnIsr, CHANGE);
        seenRise = cr_rise; seenFall = cr_fall; btnPrev = digitalRead(cr_btnPin);
      }
      if (isNight()) nightButton(); else dayButton();
    }

    bool handleButton(uint8_t b) override {
      return enabled && b == 0 && cr_btnPin >= 0;                  // button 0 is handled by btnLoop() (interrupt + every loop pass)
    }

    void addToJsonInfo(JsonObject& root) override {
      {
        JsonObject u = root["u"];
        if (u.isNull()) u = root.createNestedObject("u");
        JsonArray n = u.createNestedArray(F("Night lock"));
        isNight();                                                 // refresh dev mode expiry
        String st = !nightOn ? String(F("off")) : devMode ? String(F("DEV MODE (off)"))
                  : hm(nightStart) + "-" + hm(nightEnd) + (isNight() ? F(" now night") : F(" now day"));
        String btn = F("<button class=\"btn btn-xs\" onclick=\"requestJson({CreeperWybuch:{dev:");
        btn += devMode ? F("false") : F("true");
        btn += F("}});\">");
        btn += devMode ? F("Disable dev mode") : F("Dev mode 3h");
        btn += F("</button>");
        n.add(st);
        n.add(btn);
      }
      JsonObject user = root["u"];
      if (user.isNull()) user = root.createNestedObject("u");
      {
        JsonArray b = user.createNestedArray(F("Buzzer"));
        b.add(!bzReady ? String(F("off")) : String(F("GPIO")) + bzPin + F(", volume ") + bzVolume + (bzActive ? F(" (active)") : F("")));
        String h = F("<input type=\"range\" min=\"0\" max=\"100\" step=\"5\" value=\"");
        h += bzVolume;
        h += F("\" style=\"width:110px;vertical-align:middle\" onchange=\"requestJson({CreeperWybuch:{vol:+this.value,beep:1}});\"> ");
        h += F("<button class=\"btn btn-xs\" onclick=\"requestJson({CreeperWybuch:{beep:1}});\">Test</button>");
        b.add(h);
      }
      JsonArray a = user.createNestedArray(F("Explosion: level / max"));
      a.add(String(lastLevel) + " / " + String(maxLevel) + (exploding ? F(" BOOM!") : F("")));
      maxLevel = lastLevel;                                        // max since the previous read
    }

    void addToJsonState(JsonObject& root) override {
      JsonObject top = root.createNestedObject(FPSTR(_name));
      top[F("dev")] = devMode;
      top[F("night")] = isNight();
    }

    void readFromJsonState(JsonObject& root) override {
      JsonObject top = root[FPSTR(_name)];
      if (top.isNull()) return;
      if (!top[F("vol")].isNull()) {                 // volume slider in Info (saved in cfg)
        bzVolume = constrain(top[F("vol")].as<int>(), 0, 100);
        configNeedsWrite = true;
      }
      if (!top[F("beep")].isNull()) soundTest();
      if (top[F("dev")].isNull()) return;
      devMode = top[F("dev")].as<bool>();
      devSince = millis();
    }

    void addToConfig(JsonObject& root) override {
      JsonObject top = root.createNestedObject(FPSTR(_name));
      top[F("enabled")] = enabled;
      top[F("threshold")] = threshold;
      top[F("hold_ms")] = holdMs;
      top[F("preset")] = explodePreset;
      top[F("duration_ms")] = durationMs;
      top[F("cooldown_s")] = cooldownS;
      top[F("skip")] = skip;
      top[F("night_enabled")] = nightOn;
      top[F("night_start")] = hm(nightStart);
      top[F("night_end")] = hm(nightEnd);
      top[F("night_preset")] = nightPreset;
      top[F("night_threshold")] = nightThreshold;
      top[F("night_hold_ms")] = nightHoldMs;
      top[F("buzzer_enabled")] = bzOn;
      top[F("buzzer_pin")] = bzPin;
      top[F("buzzer_active")] = bzActive;
      top[F("buzzer_volume")] = bzVolume;
      top[F("hiss_preset")] = hissPreset;
      top[F("buzzer_quiet")] = quiet;
      top[F("timeout_min")] = timeoutMin;
    }

    bool readFromConfig(JsonObject& root) override {
      JsonObject top = root[FPSTR(_name)];
      if (top.isNull()) return false;                // our section missing (e.g. saving only AudioReactive) -> touch nothing
      bool ok = true;
      bool oldActive = bzActive, oldOn = bzOn; int8_t oldPin = bzPin;
      ok &= getJsonValue(top[F("enabled")], enabled, true);
      ok &= getJsonValue(top[F("threshold")], threshold, (uint8_t)255);
      ok &= getJsonValue(top[F("hold_ms")], holdMs, (uint16_t)65000);
      ok &= getJsonValue(top[F("preset")], explodePreset, (uint8_t)1);
      ok &= getJsonValue(top[F("duration_ms")], durationMs, (uint16_t)9000);
      ok &= getJsonValue(top[F("cooldown_s")], cooldownS, (uint16_t)20);
      ok &= getJsonValue(top[F("skip")], skip, String("1"));
      String ns = hm(nightStart), ne = hm(nightEnd);
      ok &= getJsonValue(top[F("night_enabled")], nightOn, true);
      ok &= getJsonValue(top[F("night_start")], ns, String("21:00"));
      ok &= getJsonValue(top[F("night_end")], ne, String("07:00"));
      nightStart = parseHm(ns, 21 * 60); nightEnd = parseHm(ne, 7 * 60);
      ok &= getJsonValue(top[F("night_preset")], nightPreset, (uint8_t)20);
      ok &= getJsonValue(top[F("night_threshold")], nightThreshold, (uint8_t)180);
      ok &= getJsonValue(top[F("night_hold_ms")], nightHoldMs, (uint16_t)120);
      ok &= getJsonValue(top[F("buzzer_enabled")], bzOn, true);
      ok &= getJsonValue(top[F("buzzer_pin")], bzPin, (int8_t)13);
      ok &= getJsonValue(top[F("buzzer_active")], bzActive, false);
      ok &= getJsonValue(top[F("buzzer_volume")], bzVolume, (uint8_t)55);
      ok &= getJsonValue(top[F("hiss_preset")], hissPreset, (uint8_t)4);
      ok &= getJsonValue(top[F("buzzer_quiet")], quiet, String("11,18"));
      ok &= getJsonValue(top[F("timeout_min")], timeoutMin, (uint16_t)60);
      if (bzVolume > 100) bzVolume = 100;
      if (bzReady && (oldActive != bzActive || oldPin != bzPin || oldOn != bzOn)) {   // mode change on the fly: reconfigure the pin
        bzTeardown(); bzSetup();
      }
      return ok;
    }

    uint16_t getId() override { return USERMOD_ID_UNSPECIFIED; }
};

const char CreeperWybuch::_name[] PROGMEM = "CreeperWybuch";

static CreeperWybuch creeper_wybuch;
REGISTER_USERMOD(creeper_wybuch);
