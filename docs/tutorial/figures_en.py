"""English labels for figures.py: Polish text -> English text, one entry per drawn line."""
import re

FILES = {
    "01_lampki.png": "01_lamps.png", "02_druk_dwukolorowy.png": "02_two_colour_print.png",
    "03_inserty.png": "03_inserts.png", "04_led_creeper.png": "04_led_creeper.png",
    "05_led_jednorozec.png": "05_led_unicorn.png", "06_lutowanie_mostka.png": "06_soldering_bridge.png",
    "07_schemat.png": "07_wiring.png",
}

EN = {
    # 1. hero
    "Cripolampa: creeper i jednorożec A80": "Cripolampa: creeper and unicorn A80",
    "Trzy klatki animacji: „Wybuch” (creeper) i „Płynąca tęcza” (jednorożec)": "Three animation frames: “Explosion” (creeper) and “Flowing rainbow” (unicorn)",
    # 2. two-colour print
    "Druk dwukolorowy frontu": "Two-colour front print",
    "Dwa pliki STL wczytane razem jako jeden obiekt z dwiema częściami": "Two STL files loaded together as one object with two parts",
    "Filament 1: PETG naturalny": "Filament 1: natural PETG",
    "Filament 2: PETG czarny": "Filament 2: black PETG",
    "Jeden obiekt, dwie części": "One object, two parts",
    "Nie rozsuwaj ich": "Do not move them apart",
    "W slicerze": "In the slicer",
    "1. Zaznacz oba pliki i dodaj razem.": "1. Select both files, add together.",
    "2. „Jeden obiekt z wieloma": "2. “Single object with multiple",
    "    częściami?” → Tak.": "    parts?” → Yes.",
    "3. Lista obiektów: każdej części": "3. Object list: give each part",
    "    przypisz jej filament.": "    its own filament.",
    "4. Warstwa 0,2 mm (pierwsza też),": "4. 0.2 mm layers (first one too),",
    "    wypełnienie 100%.": "    100% infill.",
    "5. Lico na stole, bez podpór.": "5. Face down, no supports.",
    "Przekrój: kolor zmienia się tylko na 2 pierwszych warstwach": "Cross-section: only the first 2 layers have two colours",
    "stół drukarki (tu powstaje lico lampy)": "print bed (this side becomes the lamp's face)",
    "2 warstwy = 0,4 mm": "2 layers = 0.4 mm",
    "tylko naturalny,": "natural only,",
    "razem 1,6 mm": "1.6 mm in total",
    "Uwaga: płytę LED odwróć o 180°": "Note: flip the LED plate by 180°",
    "tak leży plik STL": "as in the STL file",
    "tak drukuj": "print it like this",
    "Pliki *_LED_plate_* mają kanały na taśmę od spodu.": "In *_LED_plate_* files the strip channels face down.",
    "Obróć je w slicerze, żeby kanały były u góry.": "Rotate them in the slicer so the channels face up.",
    "Pozostałe pliki leżą już prawidłowo.": "All other files are already oriented correctly.",
    "Rysunek nie jest w skali.": "Not to scale.",
    # 3. inserts
    "Wtapianie insertów M3": "Heat-setting the M3 inserts",
    "Inserty wchodzą w ramę od tyłu, przed włożeniem frontu i pozostałych części": "Inserts go into the frame from the back, before the front and the other parts",
    "1. Ustaw": "1. Position", "2. Wtop": "2. Melt in", "3. Wyrównaj": "3. Level",
    "Insert cieńszym końcem": "Insert narrow end first",
    "w otworze ⌀4,2 × 6 mm.": "into the ⌀4.2 × 6 mm hole.",
    "Grot prosto, bez docisku.": "Tip straight, no force.",
    "Lutownica ok. 245 °C.": "Iron at about 245 °C.",
    "Sam ciężar grotu i lekki": "Weight of the iron and a",
    "docisk, ok. 90% głębokości.": "light push, to ~90% depth.",
    "Dociśnij płaskim metalem": "Press with flat metal until",
    "do równa ze słupkiem.": "flush with the post.",
    "Trzymaj kilka sekund.": "Hold for a few seconds.",
    "Creeper: 10 szt. (4 głowa + 6 tułów)": "Creeper: 10 pcs (4 head + 6 body)",
    "Jednorożec: 12 szt. (5 góra + 7 dół)": "Unicorn: 12 pcs (5 top + 7 bottom)",
    "widok od tyłu, niebieska linia = podział": "seen from the back, blue line = split",
    "Insert: M3, ⌀ zewn. ok. 4,6 mm, długość 4–5,7 mm.": "Insert: M3, outer ⌀ about 4.6 mm, length 4–5.7 mm.",
    "Śruba: M3 × 8, łeb stożkowy (DIN 7991).": "Screw: M3 × 8, countersunk (DIN 7991).",
    "Sprawdź pierwszy insert śrubą, zanim wtopisz resztę.": "Test the first insert with a screw before doing the rest.",
    # 4/5. LED layout
    "Legenda": "Legend",
    "odcinek taśmy, liczby = numery diod": "strip piece, numbers = LED numbers",
    "kierunek strzałek na taśmie (DIN → DOUT)": "direction of strip arrows (DIN → DOUT)",
    "mostek: 3 przewody (5 V, dane, GND)": "bridge: 3 wires (5 V, data, GND)",
    "kolejność lutowania odcinków": "soldering order of the pieces",
    "tu doprowadź zasilanie 5 V i GND": "connect 5 V and GND here",
    "Odcinki do pocięcia": "Pieces to cut",
    "START: dane": "START: data", "+ 5 V i GND": "+ 5 V and GND",
    "zasilanie głowy": "head power", "5 V i GND": "5 V and GND", "KONIEC:": "END:",
    "Creeper: układ i kolejność taśmy LED": "Creeper: LED strip layout and order",
    "Widok od strony diod. Tak samo leży płyta na stole i tak samo wygląda gotowa lampa od frontu.": "Seen from the LED side: the plate on the table and the finished lamp from the front look the same.",
    "Start: dioda 0, prawa stopa na dole.": "Start: LED 0, bottom of the right foot.",
    "Najpierw stopy i tułów (0–83), potem głowa (84–147).": "Feet and body first (0–83), then the head (84–147).",
    "Pomarańczowa linia przerywana: przewód": "Orange dashed line: the wire",
    "z diody 83 do 84. Biegnie za płytą LED i przechodzi": "from LED 83 to 84. It runs behind the LED plate and",
    "przez przepust 12 × 6 mm w spodzie głowy.": "through the 12 × 6 mm slot in the bottom of the head.",
    "Dioda 0 jest po prawej tylko od strony diod.": "LED 0 is on the right only when seen from the LED side.",
    "Od tyłu lampy strony są zamienione.": "From the back of the lamp, left and right are swapped.",
    "Jednorożec A80: układ i kolejność taśmy LED": "Unicorn A80: LED strip layout and order",
    "Widok od strony diod. Tak samo leżą płyty na stole i tak samo wygląda gotowa lampa od frontu.": "Seen from the LED side: the plates on the table and the finished lamp from the front look the same.",
    "Start: dioda 0, ogon u góry po lewej.": "Start: LED 0, top left of the tail.",
    "Koniec: dioda 125, pysk.": "End: LED 125, muzzle.",
    "Obie połówki płyty połóż obok siebie. Odcinki": "Lay both plate halves next to each other. The pieces",
    "przechodzą przez podział bez cięcia.": "cross the split without being cut.",
    "z nogi (dioda 112) do głowy (dioda 113),": "from the leg (LED 112) to the head (LED 113),",
    "poprowadzony za płytą LED.": "routed behind the LED plate.",
    "Kolejność według zmontowanej lampy": "Order as in the assembled lamp",
    # 6. soldering
    "Mostek między dwiema kolumnami": "Bridge between two columns",
    "Widok od strony diod, dolny koniec dwóch sąsiednich odcinków": "Seen from the LED side, bottom end of two neighbouring pieces",
    "odcinek n (koniec)": "piece n (end)",
    "odcinek n + 1 (początek)": "piece n + 1 (start)",
    "nacięcia 7 mm w płycie: przewody schodzą nimi na tył": "7 mm notches in the plate: the wires go through them to the back",
    "Jak lutować": "How to solder",
    "Potnij taśmę na linii cięcia, przez środek padów.": "Cut the strip on the cut line, through the pads.",
    "Pocynuj pady i końce przewodów. Potem tylko": "Tin the pads and the wire ends. Then just",
    "je złącz, po 1–2 sekundy na pad.": "join them, 1–2 seconds per pad.",
    "Łącz 5V z 5V, GND z GND, a DOUT z DIN": "Join 5V to 5V, GND to GND, and DOUT to DIN",
    "następnego odcinka.": "of the next piece.",
    "Czytaj opisy na taśmie. Kolejność padów": "Read the labels on the strip. The pad order",
    "zależy od producenta taśmy.": "depends on the manufacturer.",
    "Przewody 22 AWG, ok. 3–4 cm. Przełóż je przez": "22 AWG wires, about 3–4 cm. Pass them through",
    "nacięcia, żeby leżały płasko za płytą.": "the notches so they lie flat behind the plate.",
    "Sprawdź miernikiem, czy 5V i GND nie są zwarte.": "Check with a multimeter that 5V and GND are not",
    "Rób to po każdych kilku mostkach.": "shorted. Repeat this every few bridges.",
    "Najczęstszy błąd": "Most common mistake",
    "Dwa odcinki ułożone w tę samą stronę. Strzałki w sąsiednich": "Two pieces laid in the same direction. The arrows in",
    "kolumnach mają iść na przemian: w dół, w górę.": "neighbouring columns must alternate: down, up.",
    # 7. wiring
    "Schemat połączeń (taki sam w obu lampach)": "Wiring diagram (the same in both lamps)",
    "Najpierw wgraj WLED przez USB. Nie podłączaj USB i zasilacza 5 V jednocześnie.": "Flash WLED over USB first. Never connect USB and the 5 V power supply at the same time.",
    "GND (wspólna masa)": "GND (common ground)",
    "Zasilacz": "Power supply",
    "3,3 V → 5 V": "3.3 V → 5 V",
    "nóżka 14": "pin 14", "nóżki 7 i 1": "pins 7 and 1", "oraz wolne wejścia": "and unused inputs",
    "Taśma LED": "LED strip", "dioda 0": "LED 0",
    "Drugie zasilanie": "Second 5 V and", "5 V i GND: patrz": "GND feed: see the", "czerwone kółka": "red circles in the", "na układzie taśmy.": "strip layout.",
    "pasek (–) do GND": "stripe (–) to GND",
    "dotyk (opcja)": "touch (optional)", "mikrofon (opcja)": "mic (optional)", "pasywny (opcja)": "passive (optional)",
    "INMP441: VDD → 3V3, GND i L/R → GND": "INMP441: VDD → 3V3, GND and L/R → GND",
    "Czujniki zasilaj z 3V3, nie z 5 V.": "Power the sensors from 3V3, not from 5 V.",
    "100 nF między": "100 nF between", "nóżki 14 i 7": "pins 14 and 7", "(jeśli masz)": "(if you have it)",
}

# Lines built from the model data.
PATTERNS = [
    (r"Klatka (\d)", r"Frame \1"),
    (r"(\d+) × (\d+) diod\w*  \((\d+),(\d) cm\)", lambda m: f"{m[1]} × {m[2]} LED{'' if m[2] == '1' else 's'}  ({m[3]}.{m[4]} cm)"),
    (r"Razem: (\d+) odcinków, (\d+) diod", r"Total: \1 pieces, \2 LEDs"),
]

# Technical labels that are the same in both languages.
SAME = re.compile(r"[\W\d]*|\+?5 ?V|5 V, 6 A|GND|D(IN|OUT)|GPIO\d+|SD|WS|SCK|I/O|330 Ω|1000 µF / 10 V|ESP32-S3|SuperMini|"
                  r"74AHCT125N|TTP223.*|INMP441|Buzzer.*|…_front.*stl|\(unicorn/model_A80/ledmap\.json\)\.")


def translate(s):
    if s in EN:
        return EN[s]
    for pat, rep in PATTERNS:
        if re.fullmatch(pat, s):
            return re.sub(pat, rep, s)
    if SAME.fullmatch(s):
        return s
    raise KeyError(f"no English label for {s!r}, add it to figures_en.py")
