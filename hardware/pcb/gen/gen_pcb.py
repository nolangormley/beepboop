"""Build the BEEPBOOP main board PCB from design.py (run in kicad/kicad:9.0).

Places every footprint at its case position (X = x, Y = 140 - y), puts the
outline/cutouts in, then nudges bottom-side SMD parts off anything they
overlap (switch pins, other parts, board edge) with a small spiral search.
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
import design

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
NAME = 'beepboop-main'
FPDIR = '/usr/share/kicad/footprints/'
MM = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))
def cx(x): return x
def cy(y): return 140.0 - y

paths = json.load(open(os.path.join(OUT, 'paths.json')))

board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
ds = board.GetDesignSettings()
ds.SetBoardThickness(MM(1.6))
ds.m_TrackMinWidth = MM(0.127)
ds.m_MinClearance = MM(0.127)
ds.m_ViasMinSize = MM(0.45)
ds.m_MinThroughDrill = MM(0.2)
ds.m_HoleClearance = MM(0.25)
ds.m_CopperEdgeClearance = MM(0.3)
ns = ds.m_NetSettings
dnc = ns.GetDefaultNetclass()
# 0.15 mm track / 0.15 mm gap lets tracks escape the 0.4 mm-pitch RP2040
dnc.SetTrackWidth(MM(0.15)); dnc.SetClearance(MM(0.15)); dnc.SetViaDiameter(MM(0.6)); dnc.SetViaDrill(MM(0.3))

# ------------------------------------------------------------------ outline (case coords)
TAB = (3.6, 46.5, 15.0, 62.5)            # USB-C tab on the left wall
KZ = (15.0, 15.2, 251.6, 71.5)           # key zone
BAND = (105.5, 71.5, 262.5, 128.5)       # band right of the PiTFT: encoders + Pi
BOSS_NOTCH = (116.5, 122.3, 126.5, 128.5)
outline = [  # clockwise in case coords (y up)
    (KZ[0], KZ[1]), (KZ[0], TAB[1]), (TAB[0], TAB[1]), (TAB[0], TAB[3]), (KZ[0], TAB[3]), (KZ[0], KZ[3]),
    (55.66, KZ[3]), (55.66, 65.3), (63.66, 65.3), (63.66, KZ[3]),        # back-pad notch at x 59.66
    (BAND[0], KZ[3]), (BAND[0], BAND[3]), (BOSS_NOTCH[0], BAND[3]), (BOSS_NOTCH[0], BOSS_NOTCH[1]),
    (BOSS_NOTCH[2], BOSS_NOTCH[1]), (BOSS_NOTCH[2], BAND[3]), (BAND[2], BAND[3]), (BAND[2], BAND[1]),
    (KZ[2], BAND[1]), (KZ[2], KZ[1]),
]
holes_rect = [(113.93, 65.3, 121.93, 73.5), (195.57, 65.3, 203.57, 73.5)]   # back plate-pad slots
ENC_HOLE_D = 7.5
enc_holes = [(ex, design.ENC_Y) for ex in design.ENC_X]

def add_poly(pts, layer=pcbnew.Edge_Cuts, width=0.1):
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(cx(a[0]), cy(a[1]))); s.SetEnd(V(cx(b[0]), cy(b[1])))
        s.SetLayer(layer); s.SetWidth(MM(width)); board.Add(s)
add_poly(outline)
for r in holes_rect:
    add_poly([(r[0], r[1]), (r[0], r[3]), (r[2], r[3]), (r[2], r[1])])
for (hx, hy) in enc_holes:
    c = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_CIRCLE)
    c.SetCenter(V(cx(hx), cy(hy))); c.SetEnd(V(cx(hx) + ENC_HOLE_D / 2, cy(hy)))
    c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(MM(0.1)); board.Add(c)

def inside_outline(x, y):
    """point in polygon (case coords), not inside any cutout"""
    n, inside = len(outline), False
    for i in range(n):
        (x1, y1), (x2, y2) = outline[i], outline[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    if not inside:
        return False
    for r in holes_rect:
        if r[0] <= x <= r[2] and r[1] <= y <= r[3]:
            return False
    for hx, hy in enc_holes:
        if math.hypot(x - hx, y - hy) < ENC_HOLE_D / 2:
            return False
    return True

# ------------------------------------------------------------------ nets
netobj = {}
def net(n):
    if n not in netobj:
        ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni); netobj[n] = ni
    return netobj[n]
for n in sorted(design.nets):
    net(n)

# battery / charger / buck input paths are routed at 0.4 mm (so the router can reach the 0.5 mm-pitch
# charger pins) and widened to up to 1 mm afterwards wherever there is room (gen/finish.py).
HIGH = ['VBAT', 'BATT_P', 'BATT_N', 'PROT_D', 'BUCK_SW', 'CHG_SW', 'CHG_PMID', 'CHG_SNS']
POWER = ['+5V', 'USB_VBUS', 'SPK_P', 'SPK_N', '+5VA']
hc = pcbnew.NETCLASS('HighCurrent'); hc.SetTrackWidth(MM(0.4)); hc.SetClearance(MM(0.15)); hc.SetViaDiameter(MM(0.8)); hc.SetViaDrill(MM(0.4))
pw = pcbnew.NETCLASS('Power'); pw.SetTrackWidth(MM(0.4)); pw.SetClearance(MM(0.15)); pw.SetViaDiameter(MM(0.8)); pw.SetViaDrill(MM(0.4))
ns.SetNetclass('HighCurrent', hc)
ns.SetNetclass('Power', pw)
for n in HIGH:
    ns.SetNetclassPatternAssignment(n, 'HighCurrent')
for n in POWER:
    ns.SetNetclassPatternAssignment(n, 'Power')

# ------------------------------------------------------------------ footprints
def load(fpid):
    lib, name = fpid.split(':')
    f = pcbnew.FootprintLoad(FPDIR + lib + '.pretty', name)
    if f is None:
        raise SystemExit('missing footprint ' + fpid)
    return f

def flip(f):
    f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

def pads_at(f):
    return {p.GetNumber(): (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)) for p in f.Pads()}

placed = []
for p in design.parts:
    if p['ref'].startswith('#') or not p['fp']:
        continue
    f = load(p['fp'])
    f.SetReference(p['ref']); f.SetValue(p['value'])
    f.SetFPIDAsString(p['fp'])
    if p['ref'] in paths['paths']:
        f.SetPath(pcbnew.KIID_PATH(paths['paths'][p['ref']]))
        sheet = p['sheet']
        f.SetSheetfile(sheet + '.kicad_sch'); f.SetSheetname(paths['names'][sheet])
    for k in ('mpn', 'lcsc'):
        if p[k]:
            fld = pcbnew.PCB_FIELD(f, f.GetNextFieldOrdinal() if hasattr(f, 'GetNextFieldOrdinal') else 10, k.upper())
            fld.SetText(p[k]); fld.SetVisible(False); fld.SetLayer(pcbnew.F_Fab); f.AddField(fld)
    if p['dnp']:
        f.SetDNP(True)
    board.Add(f)
    pos = p['pos']
    if pos == 'PI':
        # socket on the underside, pad 1 exactly over Pi pin 1, pins 3,5.. along +x, pin 2 towards the back wall
        flip(f)
        tgt1 = (cx(design.PI_PIN1[0]), cy(design.PI_PIN1[1]))
        for rot in (0, 90, 180, 270):
            f.SetOrientationDegrees(rot)
            f.SetPosition(V(0, 0))
            pa = pads_at(f)
            d3 = (pa['3'][0] - pa['1'][0], pa['3'][1] - pa['1'][1])
            d2 = (pa['2'][0] - pa['1'][0], pa['2'][1] - pa['1'][1])
            if abs(d3[0] - 2.54) < 0.01 and abs(d2[1] + 2.54) < 0.01:
                break
        else:
            raise SystemExit('no socket orientation matches the Pi pinout')
        pa = pads_at(f)
        f.SetPosition(V(tgt1[0] - pa['1'][0], tgt1[1] - pa['1'][1]))
    elif isinstance(pos, tuple) and pos[0] == 'MX':
        x, y = cx(pos[1]), cy(pos[2])
        f.SetPosition(V(x + 2.54, y - 5.08))        # footprint origin is pad 1; switch centre at (-2.54, +5.08)
    elif isinstance(pos, tuple) and pos[0] == 'KD':
        x, y = cx(pos[1]), cy(pos[2])
        f.SetPosition(V(x, y + 4.6)); f.SetOrientationDegrees(0); flip(f)
    elif isinstance(pos, tuple) and pos[0] == 'ENC':
        x, y = cx(pos[1]), cy(pos[2])
        flip(f)                                       # body under the board
        f.SetOrientationDegrees(0)
        f.SetPosition(V(0, 0))
        # shaft centre is (7.5, 2.5) in the footprint before flipping -> mirrored after
        mp = [v for k, v in [(pp.GetNumber(), (pcbnew.ToMM(pp.GetPosition().x), pcbnew.ToMM(pp.GetPosition().y))) for pp in f.Pads()] if k == 'MP']
        sx = sum(v[0] for v in mp) / len(mp); sy = sum(v[1] for v in mp) / len(mp)
        f.SetPosition(V(x - sx, y - sy))
    elif pos is None:
        f.SetPosition(V(cx(150), cy(140)))
    else:
        f.SetPosition(V(cx(pos[0]), cy(pos[1])))
        f.SetOrientationDegrees(p['rot'])
        if p['side'] == 'B':
            flip(f)
    for pad in f.Pads():
        n = p['pins'].get(pad.GetNumber())
        if n:
            pad.SetNet(net(n))
    placed.append((p, f))

# ------------------------------------------------------------------ legalise bottom SMD parts
def bbox(f, margin=0.0):
    lay = pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd
    cy_ = f.GetCourtyard(lay)
    if cy_.OutlineCount():
        b = cy_.BBox()
        x0, y0, x1, y1 = b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()
    else:
        b = f.GetBoundingBox(False)
        x0, y0, x1, y1 = b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()
    return (pcbnew.ToMM(x0) - margin, pcbnew.ToMM(y0) - margin, pcbnew.ToMM(x1) + margin, pcbnew.ToMM(y1) + margin)

def ov(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

fixed_obst = []   # THT pads/holes of every part (they go through the board)
for p, f in placed:
    for pad in f.Pads():
        if pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
            b = pad.GetBoundingBox()
            fixed_obst.append((pcbnew.ToMM(b.GetLeft()) - 0.3, pcbnew.ToMM(b.GetTop()) - 0.3, pcbnew.ToMM(b.GetRight()) + 0.3, pcbnew.ToMM(b.GetBottom()) + 0.3))

def board_ok(bb):
    # all four corners + edge midpoints inside the outline (case coords) and no outline vertex inside
    bb = (bb[0] - 0.4, bb[1] - 0.4, bb[2] + 0.4, bb[3] + 0.4)   # 0.5 mm copper-to-edge with the 0.15 courtyard margin
    pts = [(bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3]), ((bb[0] + bb[2]) / 2, bb[1]), ((bb[0] + bb[2]) / 2, bb[3]),
           (bb[0], (bb[1] + bb[3]) / 2), (bb[2], (bb[1] + bb[3]) / 2)]
    for X, Y in pts:
        if not inside_outline(X, 140 - Y):
            return False
    for (ox, oy) in outline:
        if bb[0] < ox < bb[2] and bb[1] < 140 - oy < bb[3]:
            return False
    for r in holes_rect:
        if ov(bb, (r[0], 140 - r[3], r[2], 140 - r[1])):
            return False
    for hx, hy in enc_holes:
        if ov(bb, (hx - 4.0, 140 - hy - 4.0, hx + 4.0, 140 - hy + 4.0)):
            return False
    return True

bottom_taken = []
movable = []
for p, f in placed:
    tht = any(pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for pad in f.Pads())
    if f.IsFlipped() and tht:
        bottom_taken.append(bbox(f, 0.2))
    elif f.IsFlipped():
        movable.append((p, f))
# big parts first
movable.sort(key=lambda pf: -((bbox(pf[1])[2] - bbox(pf[1])[0]) * (bbox(pf[1])[3] - bbox(pf[1])[1])))
moved = []
for p, f in movable:
    pos0 = f.GetPosition()
    own_pads = set()
    def ok(bb):
        if not board_ok(bb):
            return False
        if any(ov(bb, o) for o in fixed_obst):
            return False
        if any(ov(bb, o) for o in bottom_taken):
            return False
        return True
    found = False
    for r in [i * 0.25 for i in range(0, 120)]:
        steps = max(1, int(2 * math.pi * r / 0.25)) if r else 1
        for k in range(steps):
            a = 2 * math.pi * k / steps
            f.SetPosition(pcbnew.VECTOR2I(pos0.x + MM(r * math.cos(a)), pos0.y + MM(r * math.sin(a))))
            bb = bbox(f, 0.15)
            if ok(bb):
                found = True
                break
        if found:
            break
    if not found:
        f.SetPosition(pos0)
        print('could not place', p['ref'])
    else:
        if r > 0:
            moved.append((p['ref'], round(r, 2)))
    bottom_taken.append(bbox(f, 0.15))
print('moved', len(moved), 'parts; largest moves:', sorted(moved, key=lambda m: -m[1])[:12])

# ------------------------------------------------------------------ zones: GND on In1 and both outer layers, +5V on In2
def zone(layer, netname, prio=0, pts=None):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(net(netname)); z.SetAssignedPriority(prio)
    z.SetMinThickness(MM(0.2)); z.SetLocalClearance(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in (pts or outline):
        ol.Append(MM(cx(x)), MM(cy(y)))
    board.Add(z)
    return z
zone(pcbnew.In1_Cu, 'GND')
z5 = zone(pcbnew.In2_Cu, '+5V')
# cut the island (plus a 0.5 mm gap) out of the +5V outline, so the autorouter's planes don't overlap
_xs = [x for x, _ in design.V33_ISLAND]; _ys = [y for _, y in design.V33_ISLAND]
z5.Outline().NewHole()
for (x, y) in [(min(_xs) - 0.5, max(_ys) + 0.5), (max(_xs) + 0.5, max(_ys) + 0.5), (max(_xs) + 0.5, min(_ys) - 0.5), (min(_xs) - 0.5, min(_ys) - 0.5)]:
    z5.Outline().Append(MM(cx(x)), MM(cy(y)), 0, 0)
# +3V3 island in the +5V layer under the RP2040 block: its supply pins drop straight to a plane
# instead of a surface track ringing the chip (which walled its pins in)
zone(pcbnew.In2_Cu, '+3V3', prio=1, pts=design.V33_ISLAND)

# ------------------------------------------------------------------ silkscreen text
def silk(t, x, y, layer=pcbnew.F_SilkS, size=1.5, mirror=False):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(t); tx.SetPosition(V(cx(x), cy(y))); tx.SetLayer(layer)
    tx.SetTextSize(V(size, size)); tx.SetTextThickness(MM(size * 0.15))
    if mirror:
        tx.SetMirrored(True)
    board.Add(tx)
silk('BEEPBOOP main board rev 0.2', 205.0, 76.0, pcbnew.B_SilkS, 2.0, True)
silk('Pi 40-pin underneath: pin 1 here', 213.0, 116.5, pcbnew.B_SilkS, 1.2, True)
silk('OTTO-based synth. Not affiliated with Bitfield Audio.', 205.0, 79.0, pcbnew.B_SilkS, 1.0, True)

board.SetFileName(os.path.join(OUT, NAME + '.kicad_pcb'))
pcbnew.SaveBoard(os.path.join(OUT, NAME + '.kicad_pcb'), board)
print('saved')
