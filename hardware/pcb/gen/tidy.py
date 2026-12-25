"""Remove what the routers leave behind, as KiCad's DRC reports it: tracks with a loose end (escape
stubs the autorouter didn't use, dead-end jogs), vias connected on one layer only, and stacked
duplicate vias.  Run it, re-run DRC, repeat until nothing changes.
usage: tidy.py board.kicad_pcb drc.rpt"""
import re, sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
rpt = open(sys.argv[2]).read()
MM, TO = pcbnew.FromMM, pcbnew.ToMM
GRAVE = []          # removed items must outlive the save (SWIG ownership)
LAYER = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu}

def near(p, x, y):
    return abs(TO(p.x) - x) < 0.0006 and abs(TO(p.y) - y) < 0.0006

def unconnected():
    b.BuildConnectivity()
    return b.GetConnectivity().GetUnconnectedCount(False)

def drop(t):
    # remove it unless that opens a connection (a stub the route joins part-way along)
    global removed
    base = unconnected()
    b.Remove(t)
    if unconnected() > base:
        b.Add(t); return
    GRAVE.append(t); removed += 1

removed = 0
for blk in rpt.split('\n[')[1:]:
    kind = blk.split(']')[0]
    if kind not in ('track_dangling', 'via_dangling'):
        continue
    m = re.search(r'@\(([-\d.]+) mm, ([-\d.]+) mm\): (Track|Via) \[([^\]]*)\] on ([^,\s]+)(?:, length ([\d.]+) mm)?', blk)
    if not m:
        continue
    x, y, what, net, lay, length = float(m.group(1)), float(m.group(2)), m.group(3), m.group(4), m.group(5), m.group(6)
    for t in b.GetTracks():
        if t.GetNetname() != net:
            continue
        if what == 'Via' and t.Type() == pcbnew.PCB_VIA_T and near(t.GetPosition(), x, y):
            drop(t); break
        if what == 'Track' and t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() == LAYER.get(lay) and \
                (near(t.GetStart(), x, y) or near(t.GetEnd(), x, y)) and abs(TO(t.GetLength()) - float(length)) < 0.001:
            drop(t); break

seen, dup = set(), 0
for v in list(b.GetTracks()):
    if v.Type() != pcbnew.PCB_VIA_T: continue
    k = (v.GetNetCode(), v.GetPosition().x, v.GetPosition().y)
    if k in seen:
        b.Remove(v); GRAVE.append(v); dup += 1
    else:
        seen.add(k)
print('tidy: removed', removed, 'dangling,', dup, 'duplicate vias')
pcbnew.SaveBoard(sys.argv[1], b)
