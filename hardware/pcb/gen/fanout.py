"""Fan SMD pads on plane nets (GND -> In1, +5V -> In2) out to a via, before autorouting."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
MM = pcbnew.FromMM
PLANES = {'GND', '+5V'}
VIA_D, VIA_DR, TW = 0.6, 0.3, 0.3
obst = []   # (x, y, r) circles approx for pads, mm
for f in b.GetFootprints():
    for p in f.Pads():
        bb = p.GetBoundingBox()
        obst.append((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()), p))
edge = b.GetBoardEdgesBoundingBox()
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)
vias = []
def free(x, y, r, own):
    for (x0, y0, x1, y1, p) in obst:
        if p is own: continue
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        if math.hypot(dx, dy) < r + 0.2: return False
    for (vx, vy) in vias:
        if math.hypot(vx - x, vy - y) < VIA_D + 0.25: return False
    if not outline.Contains(pcbnew.VECTOR2I(MM(x), MM(y))): return False
    # keep 0.6 mm from the edge
    for a in range(0, 360, 45):
        if not outline.Contains(pcbnew.VECTOR2I(MM(x + 0.9 * math.cos(math.radians(a))), MM(y + 0.9 * math.sin(math.radians(a))))): return False
    return True
def seg_free(x0, y0, x1, y1, own, net):
    n = 6
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n; y = y0 + (y1 - y0) * i / n
        for (a0, b0, a1, b1, p) in obst:
            if p is own or p.GetNetname() == net: continue
            dx = max(a0 - x, 0, x - a1); dy = max(b0 - y, 0, y - b1)
            if math.hypot(dx, dy) < TW / 2 + 0.26: return False
    return True
count = miss = 0
for f in b.GetFootprints():
    fc = f.GetPosition()
    for p in f.Pads():
        if p.GetNetname() not in PLANES or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        layer = pcbnew.B_Cu if p.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu
        px, py = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
        cxm, cym = pcbnew.ToMM(fc.x), pcbnew.ToMM(fc.y)
        base = math.atan2(py - cym, px - cxm) if (abs(px - cxm) + abs(py - cym)) > 0.05 else 0
        w_, h_ = pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)
        if w_ > 1.1 and h_ > 1.1 and f.GetReference().startswith('U'):   # IC exposed pad: vias in the pad
            n = 2 if min(w_, h_) > 2.0 else 1
            offs = [(-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)] if n == 2 else [(0, 0)]
            for ox, oy in offs:
                v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(px + ox), MM(py + oy)))
                v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(p.GetNet()); b.Add(v)
            count += 1
            continue
        sz = max(pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)) / 2
        done = False
        for dist in (sz + 0.75, sz + 1.0, sz + 1.4, sz + 1.9, sz + 2.5):
            for da in (0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180):
                a = base + math.radians(da)
                vx, vy = px + dist * math.cos(a), py + dist * math.sin(a)
                if free(vx, vy, VIA_D / 2, p) and seg_free(px, py, vx, vy, p, p.GetNetname()):
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(vx), MM(vy)))
                    v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DR)); v.SetNet(p.GetNet()); b.Add(v)
                    t = pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(v.GetPosition())
                    t.SetWidth(MM(TW)); t.SetLayer(layer); t.SetNet(p.GetNet()); b.Add(t)
                    vias.append((vx, vy)); done = True; break
            if done: break
        count += done; miss += (not done)
        if not done: print('no fanout for', f.GetReference(), p.GetNumber())
print('fanned out', count, 'missed', miss)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
