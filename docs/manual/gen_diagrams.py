#!/usr/bin/env python3
"""Draw the BEEPBOOP manual's diagrams as plain SVG (no dependencies).

    python3 docs/manual/gen_diagrams.py          # writes docs/manual/img/*.svg

Edit the tables below when the wiring or keymap changes, then re-run.
"""
import os
from html import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")

FONT = "font-family='DejaVu Sans, Helvetica, Arial, sans-serif'"
C = {
    "bg": "#ffffff", "ink": "#1d1d1f", "mute": "#8a8a8e", "line": "#c7c7cc", "panel": "#e9e9ec",
    "key": "#2f9e57", "key_off": "#9fb8a8", "fn": "#ff8a00",
    "blue": "#2f7df6", "green": "#27a845", "yellow": "#e6b800", "red": "#e5383b",
    "power": "#d62828", "gnd": "#333333", "data": "#2f7df6", "audio": "#8e44ad", "spi": "#16a085",
    "uart": "#e67e22", "box": "#f4f4f6", "row": "#6c5ce7",
}


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill=C["box"], stroke=C["ink"], sw=1.5, r=8, extra=""):
        self.add(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}' {extra}/>")

    def circle(self, cx, cy, r, fill, stroke=C["ink"], sw=1.5):
        self.add(f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>")

    def text(self, x, y, s, size=14, fill=C["ink"], anchor="start", weight="normal", italic=False):
        st = " font-style='italic'" if italic else ""
        lines = str(s).split("\n")
        for i, line in enumerate(lines):
            self.add(f"<text x='{x}' y='{y + i * size * 1.2}' font-size='{size}' fill='{fill}' text-anchor='{anchor}' "
                     f"font-weight='{weight}'{st} {FONT}>{escape(line)}</text>")

    def line(self, pts, color, sw=2.5, dash=None, arrow=False):
        d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(pts))
        da = f" stroke-dasharray='{dash}'" if dash else ""
        mk = f" marker-end='url(#arr-{color[1:]})'" if arrow else ""
        self.add(f"<path d='{d}' fill='none' stroke='{color}' stroke-width='{sw}' stroke-linejoin='round'{da}{mk}/>")

    def box(self, x, y, w, h, title, sub="", fill=C["box"], tsize=15):
        self.rect(x, y, w, h, fill=fill)
        self.text(x + w / 2, y + 22, title, size=tsize, anchor="middle", weight="bold")
        if sub:
            self.text(x + w / 2, y + 22 + tsize * 1.25, sub, size=11.5, fill="#444", anchor="middle")

    def save(self, name):
        colors = {v for v in C.values()}
        markers = "".join(
            f"<marker id='arr-{c[1:]}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'>"
            f"<path d='M0,0 L10,5 L0,10 z' fill='{c}'/></marker>" for c in colors)
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' width='{self.w}' height='{self.h}'>"
               f"<defs>{markers}</defs><rect width='100%' height='100%' fill='{C['bg']}'/>" + "".join(self.parts) + "</svg>\n")
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        print("wrote", name)


# ---------------------------------------------------------------- keymap / top panel
# Key positions match keycaps/FINAL/final_top_engraved.png (1600 x 850 px render of the top panel).
# Each key: (x, y, w, h, main legend, FN legend, main works?, FN works?)
SQ = 112
LEFT = [  # 2x3 block, back row first
    (27, 405, "MASTER", "", True, False), (150, 405, "FN", "(hold)", True, True),
    (27, 530, "+", "", True, False), (150, 530, "−", "", True, False),
    (27, 653, "PLAY", "TW2", True, False), (150, 653, "REC", "", True, False),
]
WHITE = ["C", "D", "E", "F", "G", "A", "B", "C", "D", "SHIFT"]
WHITE_X = [355, 479, 602, 725, 849, 972, 1095, 1218, 1342, 1465]
BLACK = [("C#", "PAGE A", 417), ("D#", "PAGE B", 540), ("F#", "PAGE C", 787), ("G#", "PAGE D", 910),
         ("A#", "Σ", 1033), ("C#", "Ω", 1280), ("D#", "TW1", 1403)]
# function row: main, FN (as on the caps), main works?, FN works?
FROW = [("ARP", "SLOTS", True, True), ("SYNTH", "SEQ", True, False), ("ENV", "TAKES", True, True),
        ("VOICES", "LOOPER", True, True), ("FX1", "MIXER", False, False), ("FX2", "SETTINGS", False, False),
        ("SENDS", "EXT", False, False)]
FROW_X = [438, 614, 790, 966, 1142, 1318, 1495]
ENC = [("blue", 720), ("green", 860), ("yellow", 1000), ("red", 1140)]


def keycap(s, x, y, main, fn, ok_main, ok_fn, w=SQ, h=SQ, round_=False):
    fill = C["key"] if ok_main else C["key_off"]
    if round_:
        s.circle(x, y, 53, fill, stroke="#1e6b3a", sw=2)
        s.text(x, y - 4, main, size=19 if len(main) <= 5 else 15, fill="white", anchor="middle", weight="bold")
        s.text(x, y + 26, fn, size=13, fill=C["fn"] if ok_fn else "#ffe2bf", anchor="middle", weight="bold")
        return
    s.rect(x, y, w, h, fill=fill, stroke="#1e6b3a", sw=2, r=6)
    s.text(x + 12, y + 36, main, size=30 if len(main) <= 2 else (21 if len(main) <= 4 else 17), fill="white", weight="bold")
    if fn:
        s.text(x + w - 10, y + h - 14, fn, size=14, fill=C["fn"] if ok_fn else "#ffe2bf", anchor="end", weight="bold")


def draw_keymap():
    s = Svg(1600, 1010)
    s.rect(0, 0, 1600, 385, fill="#d9d9dc", stroke="none", r=0)
    s.rect(0, 385, 1600, 420, fill="#c9c9cd", stroke="none", r=0)
    # speaker grille
    for i in range(-2, 3):
        for j in range(-3, 4):
            if i * i + j * j <= 10:
                s.circle(70 + j * 17 + (8 if i % 2 else 0), 200 + i * 17, 5.5, "#a5a5aa", stroke="none")
    s.text(70, 300, "speaker", size=14, fill=C["mute"], anchor="middle")
    # screen
    s.rect(255, 95, 302, 230, fill="#202024", stroke="#111", sw=3, r=2)
    s.text(406, 205, "2.2\" screen", size=18, fill="#ddd", anchor="middle")
    s.text(406, 230, "320 x 240", size=14, fill="#aaa", anchor="middle")
    s.text(255, 80, "DMTR-1", size=22, fill=C["fn"], weight="bold")
    s.text(930, 80, "BEEPBOOP", size=26, fill=C["fn"], anchor="middle", weight="bold")
    # encoders
    for i, (col, x) in enumerate(ENC):
        s.circle(x, 210, 55, "#b8913a", stroke="#6b5520", sw=2)
        s.circle(x, 210, 20, C[col], stroke="none")
        s.text(x, 300, f"{i + 1} {col.upper()}", size=16, fill=C[col] if col != "yellow" else "#b38f00",
               anchor="middle", weight="bold")
        s.text(x, 320, "turn = ±   press = click", size=11, fill=C["mute"], anchor="middle")
    # vents
    for i in range(13):
        s.rect(1215 + i * 29, 60, 12, 310, fill="#bdbdc2", stroke="none", r=6)
    s.text(1400, 40, "vents over the Pi", size=14, fill=C["mute"], anchor="middle")
    # keys
    for (x, y, m, f, okm, okf) in LEFT:
        keycap(s, x, y, m, f, okm, okf)
    for (m, f, x), okf in zip(BLACK, [True, True, True, True, False, False, False]):
        keycap(s, x, 530, m, f, True, okf)
    for i, (m, x) in enumerate(zip(WHITE, WHITE_X)):
        keycap(s, x, 653, m, f"SLOT {i}", True, True)
    for (m, f, okm, okf), x in zip(FROW, FROW_X):
        keycap(s, x, 460, m, f, okm, okf, round_=True)
    # legend
    y = 840
    s.rect(30, y, 34, 34, fill=C["key"], stroke="#1e6b3a", r=4)
    s.text(76, y + 23, "works now", size=17)
    s.rect(230, y, 34, 34, fill=C["key_off"], stroke="#1e6b3a", r=4)
    s.text(276, y + 23, "not built in OTTO yet (does nothing)", size=17)
    s.text(650, y + 23, "ORANGE", size=17, fill=C["fn"], weight="bold")
    s.text(732, y + 23, "= hold FN + key.  Pale orange = FN function not built yet.", size=17)
    s.text(30, y + 75, "Big legend = key alone.  SHIFT (right end of the white row) is held with other keys.  "
                       "The 17 keyboard keys play C3 to D#4; SHIFT + (+ / −) changes the octave.", size=15, fill="#444")
    s.text(30, y + 102, "Hold SHIFT + MASTER for 3 s to save and shut down.  FN + F3 (SAMPLER on the cap) opens TAKES.",
           size=15, fill="#444")
    s.save("keymap.svg")


# ---------------------------------------------------------------- Pi header map
HEADER = {  # pin: (label, used by, colour)
    1: ("3V3", "PiTFT 3V3", "power"), 2: ("5V", "← buck 5 V IN", "power"),
    3: ("GPIO2 SDA", "JustBoom (I2C)", "audio"), 4: ("5V", "PiTFT 5V", "power"),
    5: ("GPIO3 SCL", "JustBoom (I2C)", "audio"), 6: ("GND", "buck GND", "gnd"),
    8: ("GPIO14 TXD", "→ Pico GP1 (RX)", "uart"), 9: ("GND", "", "gnd"),
    10: ("GPIO15 RXD", "← Pico GP0 (TX)", "uart"), 12: ("GPIO18 BCLK", "JustBoom + amp BCLK", "audio"),
    14: ("GND", "Pico GND", "gnd"), 17: ("3V3", "", "power"),
    19: ("GPIO10 MOSI", "PiTFT MOSI", "spi"), 20: ("GND", "", "gnd"),
    22: ("GPIO25", "PiTFT DC", "spi"), 23: ("GPIO11 SCLK", "PiTFT SCLK", "spi"),
    24: ("GPIO8 CE0", "PiTFT CS", "spi"), 25: ("GND", "", "gnd"),
    27: ("ID_SD", "JustBoom EEPROM", "audio"), 28: ("ID_SC", "JustBoom EEPROM", "audio"),
    30: ("GND", "", "gnd"), 34: ("GND", "amp GND", "gnd"), 35: ("GPIO19 LRCLK", "JustBoom + amp LRC", "audio"),
    37: ("GPIO26", "amp SD: speaker on / off", "audio"),
    38: ("GPIO20", "free: future I2S ADC in", None), 39: ("GND", "", "gnd"),
    40: ("GPIO21 DOUT", "JustBoom + amp DIN", "audio"),
}
GPIO_NAMES = {7: "GPIO4", 11: "GPIO17", 13: "GPIO27", 15: "GPIO22", 16: "GPIO23", 18: "GPIO24", 21: "GPIO9 MISO",
              26: "GPIO7 CE1", 29: "GPIO5", 31: "GPIO6", 32: "GPIO12", 33: "GPIO13", 36: "GPIO16", 37: "GPIO26"}


def draw_header():
    s = Svg(1180, 930)
    s.text(590, 34, "Raspberry Pi 40-pin header (also the JustBoom's P2 breakout): who uses which pin", size=20,
           anchor="middle", weight="bold")
    s.text(590, 58, "Odd pins are the row nearer the HDMI side of the breakout. Pin 1 has the square pad.", size=13,
           fill="#555", anchor="middle")
    x0, y0, dy = 545, 90, 38
    s.rect(x0 - 10, y0 - 22, 100, 20 * dy + 8, fill="#222", stroke="#000", r=4)
    for pin in range(1, 41):
        row, col = (pin - 1) // 2, (pin - 1) % 2
        cx, cy = x0 + 20 + col * 50, y0 + row * dy
        lab, use, colr = HEADER.get(pin, (GPIO_NAMES.get(pin, ""), "", None))
        fill = C[colr] if colr else "#666"
        if pin == 1:
            s.rect(cx - 12, cy - 12, 24, 24, fill=fill, stroke="#fff", sw=1.5, r=2)
        else:
            s.circle(cx, cy, 12, fill, stroke="#fff", sw=1.5)
        s.text(cx, cy + 4.5, str(pin), size=11, fill="white", anchor="middle", weight="bold")
        txt_fill = C["ink"] if (use or colr) else C["mute"]
        if col == 0:
            s.text(cx - 34, cy - 2, lab, size=13, fill=txt_fill, anchor="end", weight="bold" if use else "normal")
            if use:
                s.text(cx - 34, cy + 13, use, size=11.5, fill="#444", anchor="end")
        else:
            s.text(cx + 26, cy - 2, lab, size=13, fill=txt_fill, weight="bold" if use else "normal")
            if use:
                s.text(cx + 26, cy + 13, use, size=11.5, fill="#444")
    y = y0 + 20 * dy + 20
    for i, (k, name) in enumerate([("power", "power"), ("gnd", "ground"), ("audio", "JustBoom / I2S / I2C"),
                                   ("spi", "screen (SPI)"), ("uart", "Pico serial link")]):
        s.circle(120 + i * 200, y, 9, C[k], stroke="none")
        s.text(136 + i * 200, y + 5, name, size=14)
    s.text(590, y + 34, "PiTFT pin 12 (backlight PWM) and its ID pins 27/28 are NOT wired. Its 4 buttons (GPIO 17/22/23/27) are unused.",
           size=13, fill="#555", anchor="middle")
    s.save("pi-header.svg")


# ---------------------------------------------------------------- power chain
def draw_power():
    s = Svg(1180, 560)
    s.text(590, 34, "Power: 2S lithium pack → protection → fuse → switch → 5 V buck → everything", size=20,
           anchor="middle", weight="bold")
    P, G = C["power"], C["gnd"]
    s.box(30, 90, 190, 110, "2× 18650", "Samsung 35E, in series\n7.4 V nom, 8.4 V full\n≈25 Wh")
    s.box(290, 90, 170, 110, "2S BMS", "protection board\nB−  BM  B+\nP+  P−")
    s.box(530, 90, 110, 110, "FUSE", "5 A\non P+")
    s.box(710, 90, 180, 110, "POWER SWITCH", "12 mm latching\npushbutton, LED ring\n(left wall)")
    s.box(960, 90, 190, 110, "5 V BUCK", "TPS565201 board\nset to 4.9 V")
    s.box(290, 300, 170, 100, "USB-C CHARGER", "IP2326 2S board\n(left wall)")
    # pack lines
    s.line([(220, 125), (290, 125)], P, arrow=True); s.text(255, 118, "B+", 12, P, "middle")
    s.line([(220, 145), (290, 145)], "#888"); s.text(255, 160, "BM", 12, "#888", "middle")
    s.line([(220, 175), (290, 175)], G); s.text(255, 192, "B−", 12, G, "middle")
    s.line([(460, 125), (530, 125)], P, arrow=True); s.text(495, 118, "P+", 12, P, "middle")
    s.line([(640, 125), (710, 125)], P, arrow=True)
    s.line([(890, 125), (960, 125)], P, arrow=True); s.text(925, 118, "VIN", 12, P, "middle")
    s.line([(460, 180), (500, 180), (500, 230), (1000, 230), (1000, 200)], G); s.text(740, 246, "P− = GND", 12, G, "middle")
    # charger to pack side (before switch)
    s.line([(505, 125), (505, 330), (460, 330)], P, dash="6 4"); s.text(512, 300, "BAT+", 12, P)
    s.line([(480, 230), (480, 370), (460, 370)], G, dash="6 4"); s.text(375, 418, "charges through the BMS, also with the switch off", 12, "#555", "middle")
    # 5V outputs
    outs = [("JustBoom P2 pin 2 (5V) + pin 6 (GND)", "powers Pi + DAC + PiTFT back-feed"), ("Pico VSYS (pin 39) + GND", "key scanner"),
            ("MAX98357A Vin + GND", "speaker amp"), ("switch LED ring + / −", "on indicator")]
    for i, (a, b) in enumerate(outs):
        y = 300 + i * 58
        s.rect(700, y, 450, 46, fill="#fff3f3", stroke=P, sw=1.2)
        s.text(712, y + 20, a, 14, weight="bold"); s.text(712, y + 37, b, 12, "#555")
        s.line([(1055, 200), (1055, 270), (680, 270), (680, y + 23), (700, y + 23)], P, arrow=True, sw=2)
    s.text(1055, 288, "5 V", 13, P, "start", "bold")
    s.rect(30, 440, 600, 70, fill="#f4f8ff", stroke=C["data"], sw=1.2)
    s.text(42, 462, "Battery sense: buck VIN (switched pack +) → 120 kΩ → Pico GP28 → 33 kΩ → AGND", 13, weight="bold")
    s.text(42, 482, "8.4 V full reads 1.81 V at the pin.  Below 6.4 V for 30 s: BEEPBOOP saves and shuts down.", 12, "#444")
    s.text(42, 499, "Readings under 5 V are treated as a broken sense wire and ignored.", 12, "#444")
    s.text(30, 535, "Feeding 5 V into the GPIO header bypasses the Pi's own polyfuse: the BMS and the 5 A fuse are the protection. "
                    "Never plug the Pi's micro-USB in while the pack is on.", 13, "#555")
    s.save("power.svg")


# ---------------------------------------------------------------- audio
def draw_audio():
    s = Svg(1180, 520)
    s.text(590, 34, "Audio: JustBoom → headphone / line-out jack;  I2S → MAX98357A → speaker (on / off from the Pi)",
           size=19, anchor="middle", weight="bold")
    A, P, G, D = C["audio"], C["power"], C["gnd"], C["data"]
    s.box(40, 90, 260, 170, "JustBoom DAC HAT", "PCM5122, I2S from the Pi\nline out L / R / GND\n(RCA + 3.5 mm jacks removed;\nwire to their pads)")
    s.box(440, 90, 230, 170, "HP / LINE OUT", "PJ-324M 3.5 mm, back wall\nT = L   R = R   S = GND\nswitch contacts unused:\nthe speaker does NOT\nmute on plug-in")
    s.box(820, 90, 300, 170, "MAX98357A", "I2S class-D amp, 3 W\nBCLK ← header pin 12\nLRC ← header pin 35\nDIN ← header pin 40\nVin ← 5 V,  GAIN open (9 dB)\nSD ← header pin 37 (GPIO26)")
    s.box(870, 360, 200, 90, "SPEAKER", "3 W 8 Ω cavity\n+ / − only, never to GND")
    s.line([(300, 140), (440, 140)], A, arrow=True); s.text(370, 132, "L", 12, A, "middle")
    s.line([(300, 170), (440, 170)], A, arrow=True); s.text(370, 162, "R", 12, A, "middle")
    s.line([(300, 200), (440, 200)], G); s.text(370, 192, "GND", 12, G, "middle")
    s.line([(170, 260), (170, 300), (760, 300), (760, 150), (820, 150)], D, arrow=True, dash="8 5")
    s.text(465, 318, "same I2S stream (header pins 12 / 35 / 40), JustBoom is clock master, no config change", 12, D, "middle")
    s.line([(970, 260), (970, 360)], A, arrow=True)
    s.rect(40, 360, 760, 130, fill="#fafafa", stroke="#999", r=8)
    s.text(60, 388, "Speaker on / off (MASTER screen, green knob)", 15, weight="bold")
    s.text(60, 414, "OTTO drives GPIO26 (pin 37) low to switch the amp off, and leaves it floating to play;", 13)
    s.text(60, 434, "the amp's own pull-up on SD then turns it on. Headphones and the speaker play together", 13)
    s.text(60, 454, "unless the speaker is switched off. The setting is saved.", 13)
    s.text(60, 478, "LINE IN: the back-wall IN hole is closed with a printed blanking plug (no input hardware).", 13, "#555")
    s.save("audio.svg")


# ---------------------------------------------------------------- Pico pin map
PICO_L = [  # pin 1..20 (left side, top to bottom, USB at top)
    ("GP0", "UART TX → Pi pin 10", "uart"), ("GP1", "UART RX ← Pi pin 8", "uart"), ("GND", "→ Pi GND", "gnd"),
    ("GP2", "row R0", "row"), ("GP3", "row R1", "row"), ("GP4", "row R2", "row"), ("GP5", "row R3", "row"),
    ("GND", "", "gnd"), ("GP6", "row R4", "row"), ("GP7", "column C5 (as built)", "spi"), ("GP8", "column C4", "spi"),
    ("GP9", "column C3", "spi"), ("GND", "", "gnd"), ("GP10", "column C2", "spi"), ("GP11", "column C1", "spi"),
    ("GP12", "column C0 (L-key band)", "spi"), ("GP13", "enc 1 CLK", "blue"), ("GND", "", "gnd"),
    ("GP14", "enc 1 DT", "blue"), ("GP15", "enc 1 SW", "blue")]
PICO_R = [  # pin 40..21 (right side, top to bottom)
    ("VBUS", "", None), ("VSYS", "← buck 5 V", "power"), ("GND", "← buck GND, KY-040 GND", "gnd"), ("3V3_EN", "", None),
    ("3V3 OUT", "→ all KY-040 +", "power"), ("ADC_VREF", "", None), ("GP28", "battery sense (120k / 33k)", "power"), ("AGND", "33k of the battery sense", "gnd"),
    ("GP27", "enc 4 SW", "red"), ("GP26", "enc 4 DT", "red"), ("RUN", "", None), ("GP22", "enc 4 CLK", "red"),
    ("GND", "", "gnd"), ("GP21", "enc 3 SW", "yellow"), ("GP20", "enc 3 DT", "yellow"), ("GP19", "enc 3 CLK", "yellow"),
    ("GP18", "enc 2 SW", "green"), ("GND", "", "gnd"), ("GP17", "enc 2 DT", "green"), ("GP16", "enc 2 CLK", "green")]


def draw_pico():
    s = Svg(1180, 900)
    s.text(590, 34, "Raspberry Pi Pico (QMK): pin map, seen from the top, USB end up", size=20, anchor="middle", weight="bold")
    x0, y0, dy = 520, 110, 36
    s.rect(x0, y0 - 40, 140, 20 * dy + 50, fill="#1f6f3f", stroke="#0d3b20", r=8)
    s.rect(x0 + 45, y0 - 60, 50, 30, fill="#bbb", stroke="#777", r=4); s.text(x0 + 70, y0 - 40, "USB", 11, anchor="middle")
    s.text(x0 + 70, y0 + 10 * dy, "Pico", 22, "white", "middle", "bold")
    for i, (lab, use, col) in enumerate(PICO_L):
        y = y0 + i * dy; pin = i + 1
        s.circle(x0 + 14, y, 10, C[col] if col else "#666", stroke="#fff")
        s.text(x0 + 14, y + 4, str(pin), 10, "white", "middle", "bold")
        s.text(x0 - 10, y - 1, lab, 13, C["ink"] if use or col else C["mute"], "end", "bold" if use else "normal")
        if use:
            s.text(x0 - 10, y + 13, use, 11.5, "#444", "end")
    for i, (lab, use, col) in enumerate(PICO_R):
        y = y0 + i * dy; pin = 40 - i
        s.circle(x0 + 126, y, 10, C[col] if col else "#666", stroke="#fff")
        s.text(x0 + 126, y + 4, str(pin), 10, "white", "middle", "bold")
        s.text(x0 + 150, y - 1, lab, 13, C["ink"] if use or col else C["mute"], "start", "bold" if use else "normal")
        if use:
            s.text(x0 + 150, y + 13, use, 11.5, "#444")
    s.text(590, y0 + 20 * dy + 40, "Matrix: 5 rows × 6 columns, 1N4148 per key, ROW2COL (diode band toward the column wire).",
           14, anchor="middle")
    s.text(590, y0 + 20 * dy + 62, "KY-040 boards on 3V3 OUT only: Pico pins are not 5 V tolerant. Encoder 1 is the leftmost (next to the screen).",
           13, "#555", "middle")
    s.save("pico.svg")


# ---------------------------------------------------------------- whole system
def draw_system():
    s = Svg(1200, 800)
    s.text(600, 34, "BEEPBOOP: how everything connects", size=22, anchor="middle", weight="bold")
    P, A, D, U, SP = C["power"], C["audio"], C["data"], C["uart"], C["spi"]
    s.box(40, 80, 230, 230, "POWER", "2× 18650 (2S)\n↓\n2S BMS\n↓\n5 A fuse\n↓\nlatching switch\n↓\n5 V buck (4.9 V)\n(pack voltage → Pico GP28)", fill="#fff3f3")
    s.box(40, 340, 230, 70, "USB-C charger", "left wall, charges the pack", fill="#fff3f3")
    s.line([(155, 340), (155, 310)], P, arrow=True)
    s.box(420, 260, 320, 210, "Raspberry Pi 2B", "+ JustBoom DAC HAT stacked on top\n5 V in through the HAT's P2 breakout\nOTTO + beepboop-keys services\nmicroSD (reach through floor slot)", fill="#eef5ff")
    s.box(420, 80, 320, 110, "Adafruit PiTFT 2.2\"", "320 × 240, ILI9340, not stacked:\n7 hand-wired leads to P2\n(SPI0 + DC on GPIO25)", fill="#eafaf5")
    s.line([(580, 260), (580, 190)], SP, arrow=True); s.text(590, 230, "SPI", 13, SP, weight="bold")
    s.box(890, 80, 270, 110, "Raspberry Pi Pico", "QMK firmware\nscans keys + encoders, reads battery\nsends frames over UART", fill="#fff7ee")
    s.box(890, 230, 270, 90, "30 keys + 4 encoders", "5×6 diode matrix (switch plate)\nEC11 on KY-040 boards", fill="#fff7ee")
    s.line([(1025, 230), (1025, 190)], D, arrow=True)
    s.line([(890, 150), (800, 150), (800, 330), (740, 330)], U, arrow=True)
    s.text(810, 250, "UART\n115200\npins 8/10", 12, U, weight="bold")
    s.box(890, 380, 270, 100, "MAX98357A amp", "listens to the I2S bus\non / off from Pi pin 37", fill="#f6effa")
    s.box(890, 520, 270, 70, "Speaker", "3 W 8 Ω, top-left grille", fill="#f6effa")
    s.line([(1025, 480), (1025, 520)], A, arrow=True)
    s.line([(740, 420), (890, 420)], A, arrow=True); s.text(815, 412, "I2S", 13, A, "middle", "bold")
    s.box(420, 540, 320, 90, "HP / LINE OUT jack (3.5 mm)", "back wall; speaker keeps playing", fill="#f6effa")
    s.line([(580, 470), (580, 540)], A, arrow=True); s.text(590, 515, "analog L/R", 12, A, weight="bold")
    s.box(420, 670, 320, 80, "LINE IN hole", "closed with a blanking plug: no input", fill="#f4f4f6")
    s.box(40, 470, 230, 120, "I/O plate (right wall)", "Pi's own Ethernet + 4 USB\nswappable per Pi model", fill="#eef5ff")
    s.line([(270, 530), (420, 400)], D, arrow=True)
    # 5V feed
    s.line([(270, 280), (340, 280), (340, 300), (420, 300)], P, arrow=True)
    s.line([(340, 280), (340, 60), (1180, 60), (1180, 135), (1160, 135)], P, arrow=True, sw=2)
    s.line([(1180, 135), (1180, 440), (1160, 440)], P, arrow=True, sw=2)
    s.text(800, 54, "5 V rail: Pi (via P2 pins 2/6), Pico VSYS, amp Vin, switch LED", 12, P, "middle", "bold")
    s.text(40, 790, "Colours: red = power, blue = data, orange = Pico serial link, purple = audio, teal = screen SPI.", 13, "#555")
    s.save("system.svg")


if __name__ == "__main__":
    draw_keymap(); draw_header(); draw_power(); draw_audio(); draw_pico(); draw_system()
