"""Generate the KiCad 9 hierarchical schematic from design.py.

Every symbol pin gets a global label with its net name (net-label style), so
the schematic is readable sheet by sheet and ERC-clean, and the netlist is
exactly the one in design.py.  Run inside the kicad/kicad:9.0 image.
"""
import sys, uuid, os, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, find_sym, pins, dump, unq, get, getall
import design

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
PROJECT = 'beepboop-main'
os.makedirs(OUT, exist_ok=True)
U = lambda: str(uuid.uuid5(uuid.NAMESPACE_URL, 'bb/' + next_id()))
_ctr = [0]
def next_id():
    _ctr[0] += 1
    return str(_ctr[0])

ROOT_UUID = U()
SHEETS = [('pi', 'Pi header and connectors'), ('power', 'Power: USB-C charger, protection, buck, 3V3'),
          ('mcu', 'RP2040 keyboard controller'), ('keys', 'Key matrix and encoders'), ('audio', 'Audio: DAC, ADC, speaker amp')]
SHEET_UUID = {s: U() for s, _ in SHEETS}
G = 1.27

def snap(v):
    return round(round(v / G) * G, 4)

_here = os.path.dirname(os.path.abspath(__file__))
_lib = [c for c in (os.path.join(_here, 'beepboop.kicad_sym'), os.path.join(_here, '..', 'beepboop.kicad_sym')) if os.path.exists(c)][0]
custom = parse(open(_lib).read())[0]
def get_sym(libid):
    lib, name = libid.split(':')
    if lib == 'beepboop':
        for s in getall(custom, 'symbol'):
            if unq(s[1]) == name:
                return s
        raise KeyError(libid)
    return find_sym(libid)

sym_cache = {}
PATHS = {}
def lib_symbol(libid):
    if libid not in sym_cache:
        s = copy.deepcopy(get_sym(libid))
        s[1] = '"' + libid + '"'
        sym_cache[libid] = s
    return sym_cache[libid]

def sym_bbox(libid):
    ps = pins(lib_symbol(libid))
    if not ps:
        return (-2.54, -2.54, 2.54, 2.54), ps
    xs = [p['x'] for p in ps]; ys = [p['y'] for p in ps]
    return (min(xs), min(ys), max(xs), max(ys)), ps

def prop(name, val, x, y, hide=False, ang=0):
    h = ' (hide yes)' if hide else ''
    return f'(property "{name}" "{val}" (at {x} {y} {ang}) (effects (font (size 1.27 1.27)){h}))'

def label(net, x, y, ang):
    just = 'left' if ang in (0, 90) else 'right'
    return (f'(global_label "{net}" (shape bidirectional) (at {x} {y} {ang}) (fields_autoplaced yes) '
            f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid "{U()}") '
            f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (hide yes))))')

def noconn(x, y):
    return f'(no_connect (at {x} {y}) (uuid "{U()}"))'

def text(t, x, y, size=2.0):
    t = t.replace('"', "'")
    return f'(text "{t}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{U()}"))'

def place_symbol(p, X, Y, sheet):
    libid = p['sym']
    (x0, y0, x1, y1), ps = sym_bbox(libid)
    out = []
    path = f'/{ROOT_UUID}/{SHEET_UUID[sheet]}'
    fields = [prop('Reference', p['ref'], X + 1.0, Y - y1 - 4.5),
              prop('Value', p['value'], X + 1.0, Y + (-y0) + 4.5),
              prop('Footprint', p['fp'], X, Y, hide=True),
              prop('Datasheet', '', X, Y, hide=True),
              prop('Description', p.get('note', ''), X, Y, hide=True)]
    if p['mpn']:
        fields.append(prop('MPN', p['mpn'], X, Y, hide=True))
    if p['lcsc']:
        fields.append(prop('LCSC', p['lcsc'], X, Y, hide=True))
    su = U()
    PATHS[p['ref']] = f'/{SHEET_UUID[sheet]}/{su}'
    pin_uuids = ' '.join(f'(pin "{q["num"]}" (uuid "{U()}"))' for q in ps)
    dnp = 'yes' if p['dnp'] else 'no'
    bom = 'no' if libid.startswith('Mechanical:') or libid == 'Connector:TestPoint' else 'yes'
    out.append(f'(symbol (lib_id "{libid}") (at {X} {Y} 0) (unit 1) (exclude_from_sim no) (in_bom {bom}) (on_board yes) (dnp {dnp}) '
               f'(uuid "{su}") {" ".join(fields)} {pin_uuids} '
               f'(instances (project "{PROJECT}" (path "{path}" (reference "{p["ref"]}") (unit 1)))))')
    for q in ps:
        px, py = snap(X + q['x']), snap(Y - q['y'])
        net = p['pins'].get(q['num'], 'MISSING')
        if net == 'MISSING':
            raise SystemExit(f"{p['ref']} pin {q['num']} ({q['name']}) has no net in design.py")
        if net is None:
            out.append(noconn(px, py))
        else:
            out.append(label(net, px, py, int((q['rot'] + 180) % 360)))
    return out

def layout(sheet_parts, width):
    """Shelf packing: each symbol gets a cell = pin bbox + label room."""
    items = []
    X0, Y0 = 25.4, 38.1
    x, y, shelf_h = X0, Y0, 0
    for p in sheet_parts:
        (x0, y0, x1, y1), ps = sym_bbox(p['sym'])
        maxlab = max([len(n or '') for n in p['pins'].values()] + [4]) * 1.0 + 6
        left = (-x0 if x0 < 0 else 0) + (maxlab if any(q['rot'] == 0 for q in ps) else 2)
        right = (x1 if x1 > 0 else 0) + (maxlab if any(q['rot'] == 180 for q in ps) else 2) + 10
        top = y1 + (maxlab if any(q['rot'] == 270 for q in ps) else 5)
        bot = -y0 + (maxlab if any(q['rot'] == 90 for q in ps) else 5)
        w, h = left + right, top + bot
        if x + w > width - 20:
            x = X0; y += shelf_h; shelf_h = 0
        items.append((p, snap(x + left), snap(y + top)))
        x += w; shelf_h = max(shelf_h, h)
    return items, y + shelf_h

NOTES = {
 'pi': ['The Pi (2B / 3B / 3B+ / 4, any 40-pin board) hangs face-up under this board on a 2x20 socket plus one stacking riser.',
        'Pi pin 1 sits at case (187.37, 120.54) mm. Power comes in on the Pi 5V pins 2/4 from the buck (back-powering: do not also plug the Pi micro-USB/USB-C).',
        'Pi config.txt: dtoverlay=hifiberry-dacplusadc (or hifiberry-dacplus), dtoverlay=gpio-shutdown,gpio_pin=4, dtoverlay=gpio-poweroff,gpiopin=5,active_low=1, enable_uart=1, dtparam=i2c_arm=on.'],
 'power': ['USB-C 5 V -> BQ25887 boost charger -> 2S pack (8.4 V), cell balancing via MID/CBSET. No power path: the system runs from VBAT.',
           'Battery protection HY2120-CB + 2x FS8205A on the negative side. Board GND = pack P-.',
           'Soft power: latching button feeds BUCK_EN through D + 100k; the Pi holds BUCK_EN via PWR_HOLD (GPIO5) until it has halted. PWR_SW_SENSE (GPIO4) tells it the button is off.'],
 'mcu': ['RP2040 runs the existing QMK firmware. Rows GP2-6, cols GP7-12, encoders 1-3 GP13-21 as before; encoder 4 moved to GP22/23/24 so GP26-29 stay ADC.',
         'UART0 GP0 TX -> Pi RXD (GPIO15), GP1 RX <- Pi TXD (GPIO14): same 10-byte frames as the Pico build. SWD + RUN go to Pi GPIO22/23/24, so the Pi can reflash it with openocd.',
         'USB D+/D- also go to the USB-C port: plugged into a computer while running, it is a normal QMK keyboard / UF2 bootloader (hold BOOTSEL).'],
 'keys': ['30 Kailh/Cherry MX switches, PCB-mount, 1N4148W per key, ROW2COL (row -> switch -> diode anode -> cathode -> column), same matrix as hardware/wiring.',
          'EC11 encoders mount on the UNDERSIDE: body below the board, bushing + shaft up through a 7.5 mm hole, pins soldered on top.'],
 'audio': ['PCM5122 is the I2S clock master (like HiFiBerry DAC+ Pro / DAC+ADC Pro): two tri-state oscillators, enabled by PCM5122 GPIO3 (44.1k) and GPIO6 (48k).',
           'PCM1808 line-in ADC is a slave on the same BCK/LRCK/MCLK, data to Pi GPIO20. MAX98357A takes the same DAC data, mono (L+R)/2.',
           'Headphone plug detect: the tip NC contact floats high when a plug is in -> HP_DET mutes the amp (Q5) and tells the Pi (GPIO6).'],
}

def write_sheet(sheet, title):
    sp = [p for p in design.parts if p['sheet'] == sheet]
    width = 594 if sheet == 'keys' else 420
    items, used_h = layout(sp, width)
    paper = 'A2' if width == 594 else 'A3'
    body = []
    for p, X, Y in items:
        body += place_symbol(p, X, Y, sheet)
    for i, t in enumerate(NOTES.get(sheet, [])):
        body.append(text(t, 25.4, 15.24 + i * 4.0))
    libs = ' '.join(dump(lib_symbol(l)) for l in sorted({p['sym'] for p in sp}))
    s = (f'(kicad_sch (version 20250114) (generator "beepboop-gen") (generator_version "9.0") (uuid "{SHEET_UUID[sheet]}") '
         f'(paper "{paper}") (title_block (title "BEEPBOOP main board - {title}") (rev "0.1") (company "BEEPBOOP (OTTO fork)") '
         f'(comment 1 "Generated by hardware/pcb/gen/gen_sch.py from design.py")) '
         f'(lib_symbols {libs}) {" ".join(body)} )')
    open(os.path.join(OUT, f'{sheet}.kicad_sch'), 'w').write(s)

for s, t in SHEETS:
    write_sheet(s, t)

# root sheet
blocks = []
for i, (s, t) in enumerate(SHEETS):
    x = 25.4 + (i % 3) * 90
    y = 50.8 + (i // 3) * 50
    blocks.append(f'(sheet (at {x} {y}) (size 76.2 30.48) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) '
                  f'(fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid "{SHEET_UUID[s]}") '
                  f'{prop("Sheetname", t, x, y - 0.7)} {prop("Sheetfile", s + ".kicad_sch", x, y + 31.2)} '
                  f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (page "{i+2}")))))')
root_notes = [text('BEEPBOOP main board rev 0.1: Pi HAT-style carrier with key matrix, RP2040, audio and 2S power.', 25.4, 20.0, 2.5),
              text('Hand-maintained source: hardware/pcb/gen/design.py. Regenerate with hardware/pcb/gen/build.sh.', 25.4, 26.0)]
pf = (f'(symbol (lib_id "power:PWR_FLAG") (at 0 0 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "x"))')
root = (f'(kicad_sch (version 20250114) (generator "beepboop-gen") (generator_version "9.0") (uuid "{ROOT_UUID}") (paper "A3") '
        f'(title_block (title "BEEPBOOP main board") (rev "0.1") (company "BEEPBOOP (OTTO fork)")) (lib_symbols) '
        f'{" ".join(root_notes)} {" ".join(blocks)} (sheet_instances (path "/" (page "1"))) )')
open(os.path.join(OUT, f'{PROJECT}.kicad_sch'), 'w').write(root)
import json
json.dump({'paths': PATHS, 'sheets': {s: SHEET_UUID[s] for s, _ in SHEETS}, 'names': dict(SHEETS)}, open(os.path.join(OUT, 'paths.json'), 'w'), indent=0)
print('schematic written to', OUT)
