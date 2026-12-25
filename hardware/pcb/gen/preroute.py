"""Add copper keep-outs along every board edge and hole edge before the Specctra export, so the
autorouter keeps tracks clear of the edge (Freerouting ignores KiCad's copper-to-edge rule).
usage: preroute.py board.kicad_pcb out.dsn   (the board file is not modified)
A routed board (build/) works too: its outer GND pours are dropped, and the autorouter carries on
from the existing tracks, which is how the last few connections get finished."""
import math, sys, pcbnew
MM = pcbnew.FromMM
b = pcbnew.LoadBoard(sys.argv[1])
edges = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
pours = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)]
for z in pours: b.Remove(z)   # (keep the list: the removed zones must outlive the export)
W = 0.4          # keep-out half width (mm): with the 0.15 track clearance, copper stays >= 0.55 mm from the edge
layers = pcbnew.LSET(); [layers.AddLayer(l) for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)]
def keepout(pts):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayerSet(layers)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False)
    z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(MM(x), MM(y))
    b.Add(z)
for d in edges:
    if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
        x1, y1 = pcbnew.ToMM(d.GetStart().x), pcbnew.ToMM(d.GetStart().y)
        x2, y2 = pcbnew.ToMM(d.GetEnd().x), pcbnew.ToMM(d.GetEnd().y)
        L = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny = -(y2 - y1) / L * W, (x2 - x1) / L * W
        ex, ey = (x2 - x1) / L * W, (y2 - y1) / L * W
        keepout([(x1 - ex + nx, y1 - ey + ny), (x2 + ex + nx, y2 + ey + ny), (x2 + ex - nx, y2 + ey - ny), (x1 - ex - nx, y1 - ey - ny)])
    elif d.GetShape() == pcbnew.SHAPE_T_CIRCLE:
        cx, cy = pcbnew.ToMM(d.GetCenter().x), pcbnew.ToMM(d.GetCenter().y)
        r = pcbnew.ToMM(d.GetRadius()) + W
        keepout([(cx + r * math.cos(a * math.pi / 16), cy + r * math.sin(a * math.pi / 16)) for a in range(32)])
print(pcbnew.ExportSpecctraDSN(b, sys.argv[2]))
