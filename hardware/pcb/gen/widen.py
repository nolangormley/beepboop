"""Widen the battery / charger / buck tracks wherever there is room, then refill the zones.
Runs last (after gen/fixroute.py), so wide tracks don't block the clean-up router.
usage: widen.py board.kicad_pcb"""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
MM = pcbnew.FromMM
# Widen the battery / charger / buck tracks where nothing of another net is near (0.2 mm clearance).
HIGH = {'VBAT', 'BATT_P', 'BATT_N', 'PROT_D', 'BUCK_SW', 'CHG_SW', 'CHG_PMID', 'CHG_SNS'}
others = []
for f in b.GetFootprints():
    for p in f.Pads(): others.append(p)
others += list(b.GetTracks())
def clash(t, layer):
    sh = t.GetEffectiveShape(layer)
    bb = t.GetBoundingBox(); bb.Inflate(MM(0.5))
    for o in others:
        if o is t or o.GetNetCode() == t.GetNetCode() or not o.IsOnLayer(layer): continue
        if not bb.Intersects(o.GetBoundingBox()): continue
        if o.GetEffectiveShape(layer).Collide(sh, MM(0.2)): return True
    return False
widened = 0
for t in list(b.GetTracks()):
    if t.GetNetname() not in HIGH or t.Type() != pcbnew.PCB_TRACE_T: continue
    w0 = t.GetWidth()
    for w in (1.0, 0.8, 0.6):
        if MM(w) <= w0: break
        t.SetWidth(MM(w))
        if not clash(t, t.GetLayer()): widened += 1; break
        t.SetWidth(w0)
print('widened', widened, 'tracks')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
