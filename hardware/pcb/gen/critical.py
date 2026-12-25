"""Route the RP2040's flash, USB and crystal nets first, with gen/fixroute.py's grid router on the
clean board, and lock them, so the autorouter works around them instead of boxing the pins in.
usage: critical.py board.kicad_pcb   (edits the board in place)"""
import math, sys, pcbnew
sys.path.insert(0, __import__('os').path.dirname(__file__))
import fixroute as fr

CRITICAL = ['QSPI_SD3', 'QSPI_SCLK', 'QSPI_SD0', 'QSPI_SD2', 'QSPI_SD1', 'QSPI_SS',
            'RP_USB_DP', 'RP_USB_DN', 'RP_XIN', 'RP_XOUT']
b = fr.load(sys.argv[1])
MMf = pcbnew.ToMM
FPS = sorted(b.GetFootprints(), key=lambda f: f.GetReference())   # stable order between runs


def end(p):
    lay = [pcbnew.F_Cu, pcbnew.B_Cu] if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else \
          [pcbnew.B_Cu if p.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu]
    return (MMf(p.GetPosition().x), MMf(p.GetPosition().y), lay, p.GetNetname())


done = failed = 0

# The crystal sits off the RP2040's bottom-right corner.  Its two lines leave the bottom pin row straight
# down and only then turn right, below a keep-clear band where the GPIO pins between them and the
# corner (ENC1_*, ...) drop their vias; a diagonal from the pins would wall those pins in.
u7 = [f for f in FPS if f.GetReference() == 'U7'][0]
LEAD = {'RP_XIN': 2.1, 'RP_XOUT': 2.5}       # past the pad end, mm
start = {}
xp = {q.GetNetname(): q for q in u7.Pads() if q.GetNetname() in LEAD}
for net, L in LEAD.items():
    q = xp[net]
    x, y = MMf(q.GetPosition().x), MMf(q.GetPosition().y)
    half = MMf(max(q.GetSize().x, q.GetSize().y)) / 2
    t = pcbnew.PCB_TRACK(b); t.SetStart(q.GetPosition()); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y + half + L)))
    t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(pcbnew.B_Cu); t.SetNet(q.GetNet()); t.SetLocked(True); b.Add(t)
    start[net] = (x, y + half + L, [pcbnew.B_Cu], net)
row = [q for q in u7.Pads() if abs(q.GetPosition().y - xp['RP_XIN'].GetPosition().y) < 1000 and
       q.GetPosition().x > xp['RP_XIN'].GetPosition().x]
x0 = MMf(xp['RP_XIN'].GetPosition().x) + 0.2
x1 = max(MMf(q.GetPosition().x) for q in row) + 0.4
y0 = MMf(xp['RP_XIN'].GetPosition().y) + 0.45
y1 = y0 + 1.75
block = []
for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
    for k in range(int((y1 - y0) / 0.1) + 1):    # a stack of thin no-net tracks = a temporary keep-out
        t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0 + k * 0.1)))
        t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y0 + k * 0.1))); t.SetWidth(pcbnew.FromMM(0.12))
        t.SetLayer(lay); b.Add(t); block.append(t)

for net in CRITICAL:
    pads = [p for f in FPS for p in f.Pads() if p.GetNetname() == net]
    if len(pads) < 2:
        continue
    tree = [pads[0]]
    rest = pads[1:]
    while rest:
        a, c = min(((x, y) for x in tree for y in rest),
                   key=lambda xy: (xy[0].GetPosition() - xy[1].GetPosition()).EuclideanNorm())
        ea, ec = end(a), end(c)
        if net in start:      # from the end of the crystal lead instead of the RP2040 pin
            if a.GetParentFootprint() is u7: ea = start[net]
            if c.GetParentFootprint() is u7: ec = start[net]
        made = fr.route(ec, ea, net, 0.15) or fr.route(ec, ea, net, 0.127, CLR=0.152)
        if made:
            for t in made:
                t.SetLocked(True)
            done += 1
        else:
            failed += 1; print('critical: could not pre-route', net)
        tree.append(c); rest.remove(c)
for t in block:
    b.Remove(t)
fr.GRAVE.extend(block)
print('critical: pre-routed', done, 'connections,', failed, 'left to the autorouter')
pcbnew.SaveBoard(sys.argv[1], b)
