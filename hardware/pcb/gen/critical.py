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
for net in CRITICAL:
    pads = [p for f in FPS for p in f.Pads() if p.GetNetname() == net]
    if len(pads) < 2:
        continue
    tree = [pads[0]]
    rest = pads[1:]
    while rest:
        a, c = min(((x, y) for x in tree for y in rest),
                   key=lambda xy: (xy[0].GetPosition() - xy[1].GetPosition()).EuclideanNorm())
        made = fr.route(end(c), end(a), net, 0.15) or fr.route(end(c), end(a), net, 0.127, CLR=0.152)
        if made:
            for t in made:
                t.SetLocked(True)
            done += 1
        else:
            failed += 1; print('critical: could not pre-route', net)
        tree.append(c); rest.remove(c)
print('critical: pre-routed', done, 'connections,', failed, 'left to the autorouter')
pcbnew.SaveBoard(sys.argv[1], b)
