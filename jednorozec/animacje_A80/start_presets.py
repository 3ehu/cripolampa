"""Presety startowe jednorozca A80 (10.12.2026):
 (1 Test LED usuniety 12.12.2026 na prosbe michala; ledmap1 = fizyczna zostaje na lampie)
 2 Teczowa dyskoteka - tecza przesuwa sie kolumnami od ogona do glowy (ledmap3 = kolumny)
 3 Prosty jednorozec - obraz 1:1 jak rysunek A80, oko mruga (ledmap2 = piksele pogrupowane wg koloru)
 4 Taniec do muzyki  - AudioReactive na czesciach ciala (ledmap0 = grupy z animacje_wled_A80.py)
20 Zasypianie nocne 15 min - jak u creepera, zolty jednorozec, rozowy rog, zielone oko (efekt Wolny oddech z v16),
   cala sylwetka powoli oddycha; po 15 min nightlight gasi lampe. Odpala go usermod w nocy (21-7).
 5 Blends w rytm    - efekt Jednorozec Blends (firmware v17), oko zgaszone
 6 Rozowy jednorozec - rozowy, fioletowe akcenty, fala po grzywie, oko mruga + Magiczna iskra (firmware v20)
 7 Cala rozowa       - jeden roz na calosci, oko mruga
16 = przycisk krotko (nastepny preset 2-7), 17 = przycisk dlugo (wl./wyl.).
Generuje: ledmap2.json, ledmap3.json, presets_start.json"""
import json, sys, os
sys.argv = [sys.argv[0], '--bez-gif']
import animacje_wled_A80 as A
# ID efektow z usermodu (firmware jednorozca v17; sprawdz /json/eff po zmianie firmware!)
FX_WOLNY_ODDECH, FX_JEDNOROZEC_BLENDS, FX_ISKRA = 171, 220, 221   # 221 od firmware v20
N, BLACK, C, PIDX, SEG = A.N, A.BLACK, A.C, A.PIDX, A.SEG

def rest(k0):
    return [{"id": k, "stop": 0} for k in range(k0, 20)]

def whole(name, bri, fx, sx, ix, c0, c1, rev, lm):
    segs = [{"id": 0, "start": 0, "stop": N, "n": "Calosc", "on": True, "bri": 255, "fx": fx, "sx": sx,
             "ix": ix, "pal": 0, "col": [c0, c1, BLACK], "rev": rev, "mi": False, "sel": True}] + rest(1)
    return {"n": name, "on": True, "bri": bri, "transition": 0, "ledmap": lm, "mainseg": 0, "seg": segs}

# --- ledmap2: piksele pogrupowane wg koloru z rysunku (ART_A80), w grupie kolumnami
ORDER = "ROYGBVhHWSsFfNE"
groups = []
for ch in ORDER:
    cells = sorted([rc for rc, c in SEG.pix.items() if c == ch], key=lambda rc: (rc[1], rc[0]))
    if cells: groups.append((ch, cells))
LM2 = [PIDX[rc] for ch, cells in groups for rc in cells]
# --- ledmap3: kolumny od lewej, kazda z gory w dol
LM3 = [PIDX[rc] for rc in sorted(SEG.pix, key=lambda rc: (rc[1], rc[0]))]
assert sorted(LM2) == sorted(LM3) == list(range(N))

def obrazek():
    segs, s = [], 0
    for k, (ch, cells) in enumerate(groups):
        d = {"id": k, "start": s, "stop": s + len(cells), "n": A.J.NAMES[ch][:30], "on": True, "bri": 255,
             "fx": 0, "sx": 128, "ix": 128, "pal": 0, "col": [C[ch], BLACK, BLACK], "rev": False, "mi": False,
             "sel": k == 0}
        if ch == 'E':   # mrugniecie co ok. 4,5 s: K1 powieka, K2 otwarte oko
            d.update(fx=1, sx=30, ix=12, col=[C['S'], [70, 0, 255], BLACK])   # oko: mocny fiolet, granat ginal w bieli
        segs.append(d); s += len(cells)
    segs += rest(len(segs))
    return {"n": "Prosty jednorozec", "on": True, "bri": 102, "transition": 7, "ledmap": 2, "mainseg": 0, "seg": segs}

def taniec():
    """Grzywa+ogon: Gravimeter (slupek glosnosci w teczy od konca ogona do grzywki),
    rog: Gravcenter zloty, cialo: biale z teczowymi rozblyskami na bitach (Puddlepeak, gasnie do bieli),
    nogi i kopyta: Puddles - tupia w rytm glosnosci (gasna do koloru nog), oko mruga."""
    W, S, s_, F = C['W'], C['S'], C['s'], C['F']
    st = {
        "Grzywa i ogon": dict(fx=132, sx=110, ix=170, pal=11, col=[C['R'], BLACK]),
        "Rog": dict(fx=156, sx=140, ix=200, pal=4, col=[[255, 214, 90], [255, 120, 0]]),
        "Oko": dict(fx=1, sx=30, ix=12, col=[S, [70, 0, 255]]),
        "Chrapy": dict(fx=0, col=[C['N'], BLACK]),
        "Cialo": dict(fx=144, sx=200, ix=160, pal=11, col=[[255, 205, 110], W]),
        "Cien": dict(fx=144, sx=200, ix=160, pal=11, col=[[255, 205, 110], S]),
        "Noga tylna": dict(fx=134, sx=150, ix=255, pal=11, col=[W, W]),
        "Noga przednia dalsza": dict(fx=134, sx=150, ix=255, pal=11, col=[s_, s_]),
        "Noga tylna dalsza": dict(fx=134, sx=150, ix=255, pal=11, col=[s_, s_]),
        "Noga przednia": dict(fx=134, sx=150, ix=255, pal=11, col=[W, W]),
        "Kopyta": dict(fx=134, sx=150, ix=200, pal=11, col=[F, F]),
    }
    segs = [A.seg_json(k, sg, st[sg['name']]) for k, sg in enumerate(A.SEGS)] + rest(len(A.SEGS))
    return {"n": "Taniec do muzyki", "on": True, "bri": 102, "transition": 7, "ledmap": 0, "mainseg": 0, "seg": segs}

def zasypianie():
    """Zasypianie (uwagi michala 10.12.2026): sylwetka zolta, grzywa i ogon morski turkus, rog rozowy,
    oko zielone - otwiera sie i zamyka (przechodzi w kolor ciala). Efekt "Wolny oddech" (usermod v16+, ID w FX_WOLNY_ODDECH),
    Speed 159 = okres ok. 9,4 s (o 30% wolniej niz Breathe). Plytki oddech (tlo 55% koloru) i jasnosc 16,
    bo przy bardzo niskiej jasnosci male wartosci kanalow skacza o caly krok PWM i lampa blyska."""
    BODY, MANE = [210, 150, 0], [0, 120, 120]
    HORN, EYE = [230, 40, 130], [0, 200, 0]
    dim = lambda c: [int(v * 0.7) for v in c]          # plytszy oddech = mniej widocznych schodkow
    segs, s = [], 0
    for k, (ch, cells) in enumerate(groups):
        col = MANE if ch in "ROYGBV" else HORN if ch in "hH" else EYE if ch == 'E' else BODY
        c2 = dim(BODY) if ch == 'E' else dim(col)
        segs.append({"id": k, "start": s, "stop": s + len(cells), "n": A.J.NAMES[ch][:30], "on": True, "bri": 255,
                     "fx": FX_WOLNY_ODDECH, "sx": 159, "ix": 0, "pal": 0, "col": [col, c2, BLACK],
                     "rev": False, "mi": False, "sel": k == 0})
        s += len(cells)
    segs += rest(len(segs))
    return {"n": "Zasypianie nocne 15 min", "on": True, "bri": 32, "transition": 7, "ledmap": 2, "mainseg": 0,
            "nl": {"on": True, "dur": 15, "mode": 0, "tbri": 0}, "seg": segs}

def blends():
    """Blends w rytm (12.12.2026): efekt "Jednorozec Blends" na calej sylwetce (ledmap3), oko zgaszone."""
    segs = [{"id": 0, "start": 0, "stop": N, "n": "Calosc", "on": True, "bri": 255, "fx": FX_JEDNOROZEC_BLENDS,
             "sx": 128, "ix": 128, "c1": 96, "c3": 28, "pal": 11, "col": [[255, 0, 0], BLACK, BLACK],
             "rev": False, "mi": False, "sel": True}] + rest(1)
    return {"n": "Blends w rytm", "on": True, "bri": 102, "transition": 7, "ledmap": 3, "mainseg": 0, "seg": segs}

def rozowy():
    """Caly rozowy z fioletowymi akcentami (13.12.2026), ledmap2: cialo rozowe; grzywa, ogon, rog, kopyta
    i cienie w fioletach; po pasach grzywy powoli plynie fala (Wolny oddech z faza na pas); oko mruga."""
    PINK, SHADOW, LEGS = [255, 105, 180], [215, 95, 225], [190, 80, 220]
    HOOF, HOOF2, NOSE = [150, 40, 255], [115, 30, 215], [255, 45, 120]
    MANE, MANE2, HORN, HORN2 = [165, 40, 255], [255, 70, 190], [190, 80, 255], [130, 30, 255]
    flat = {"W": PINK, "S": SHADOW, "s": LEGS, "F": HOOF, "f": HOOF2, "N": NOSE}
    segs, s = [], 0
    for k, (ch, cells) in enumerate(groups):
        d = {"id": k, "start": s, "stop": s + len(cells), "n": A.J.NAMES[ch][:30], "on": True, "bri": 255,
             "fx": 0, "sx": 128, "ix": 128, "pal": 0, "rev": False, "mi": False, "sel": k == 0}
        if ch in "ROYGBV":                     # pasy grzywy: fiolet <-> roz, kazdy pas przesuniety w fazie
            d.update(fx=FX_WOLNY_ODDECH, sx=190, ix="ROYGBV".index(ch) * 42, col=[MANE, MANE2, BLACK])
        elif ch in "hH":
            d.update(fx=FX_WOLNY_ODDECH, sx=190, ix=0 if ch == "h" else 64, col=[HORN, HORN2, BLACK])
        elif ch == "E":                        # K1 powieka = kolor ciala, K2 otwarte oko
            d.update(fx=1, sx=30, ix=12, col=[PINK, [50, 0, 200], BLACK])
        else:
            d.update(col=[flat[ch], BLACK, BLACK])
        segs.append(d); s += len(cells)
    segs += rest(len(segs))
    return {"n": "Rozowy jednorozec", "on": True, "bri": 102, "transition": 7, "ledmap": 2, "mainseg": 0, "seg": segs}

def cala_rozowa():
    """Cala rozowa, bez fioletu (13.12.2026), ledmap2: jeden roz na wszystkim, tylko oko w ciemniejszym rozu mruga."""
    PINK, EYE = [255, 105, 180], [150, 0, 60]
    e = [len(c) for ch, c in groups if ch == "E"][0]          # oko jest ostatnia grupa w ORDER
    assert groups[-1][0] == "E"
    base = {"on": True, "bri": 255, "pal": 0, "rev": False, "mi": False}
    segs = [{"id": 0, "start": 0, "stop": N - e, "n": "Cialo", "fx": 0, "sx": 128, "ix": 128,
             "col": [PINK, BLACK, BLACK], "sel": True, **base},
            {"id": 1, "start": N - e, "stop": N, "n": "Oko", "fx": 1, "sx": 30, "ix": 12,
             "col": [PINK, EYE, BLACK], "sel": False, **base}] + rest(2)
    return {"n": "Cala rozowa", "on": True, "bri": 102, "transition": 7, "ledmap": 2, "mainseg": 0, "seg": segs}

def z_iskra(p):
    """Naklada "Magiczna iskre" na gotowy preset (ledmap2/3): segment na wierzchu, mieszanie Screen (bm 10)."""
    assert p["ledmap"] in (2, 3)
    segs = [d for d in p["seg"] if d["stop"]]
    k = len(segs)
    segs.append({"id": k, "start": 0, "stop": N, "n": "Magiczna iskra", "on": True, "bri": 255, "fx": FX_ISKRA,
                 "sx": 180, "ix": 128, "pal": 0, "col": [[255, 225, 90], [255, 255, 255], BLACK],
                 "rev": False, "mi": False, "sel": False, "bm": 10})
    p["seg"] = segs + rest(k + 1)
    return p

P = {"0": {},
     "2": whole("Teczowa dyskoteka", 102, 9, 200, 160, [255, 0, 0], BLACK, True, 3),
     "3": obrazek(),
     "4": taniec(),
     "5": blends(),
     "6": z_iskra(rozowy()),
     "7": cala_rozowa(),
     "20": zasypianie(),
     "16": {"n": "Przycisk: nastepny", "ps": "2~7~"},
     "17": {"n": "Przycisk: wl/wyl", "on": "t"}}
for p in P.values():                # tryb mieszania zostaje w segmencie po zmianie presetu, wiec zawsze jawnie
    for d in p.get("seg", []):
        if d["stop"]: d.setdefault("bm", 0)
H = A.HERE
json.dump(P, open(os.path.join(H, "presets_start.json"), "w"), indent=1)
open(os.path.join(H, "ledmap2.json"), "w").write('{"n":"jednorozec A80 - obrazek","map":' + json.dumps(LM2, separators=(',', ':')) + '}\n')
open(os.path.join(H, "ledmap3.json"), "w").write('{"n":"jednorozec A80 - kolumny L-P","map":' + json.dumps(LM3, separators=(',', ':')) + '}\n')
print("ok", [(ch, len(c)) for ch, c in groups])
