"""Fan SMD pads on plane nets (GND -> In1; +5V, and +3V3 inside its island -> In2) out to a via, before autorouting."""
import pcbnew, sys, math
b = pcbnew.LoadBoard(sys.argv[1])
MM = pcbnew.FromMM
FPS = sorted(b.GetFootprints(), key=lambda f: f.GetReference())   # KiCad's own order changes from run to run
PLANES = {'GND', '+5V', '+3V3'}
In2 = [z for z in b.Zones() if z.IsOnLayer(pcbnew.In2_Cu) and not z.GetIsRuleArea()]
def plane_at(x, y):
    for z in sorted(In2, key=lambda z: -z.GetAssignedPriority()):
        if z.Outline().Contains(pcbnew.VECTOR2I(MM(x), MM(y))):
            return z.GetNetname()
    return None
def plane_of(p):
    # net of the In2 zone under this pad (highest priority first)
    for z in sorted(In2, key=lambda z: -z.GetAssignedPriority()):
        if z.Outline().Contains(p.GetPosition()):
            return z.GetNetname()
    return None
VIA_D, VIA_DR, TW = 0.6, 0.3, 0.3
obst = []   # (x, y, r) circles approx for pads, mm
for f in FPS:
    for p in f.Pads():
        bb = p.GetBoundingBox()
        obst.append((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()), p))
edge = b.GetBoardEdgesBoundingBox()
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)
vias = []
# fine-pitch parts (QFN / WQFN): keep other parts' vias 1.2 mm off their pins, so every pin keeps an
# escape path for the router
FINE = set()
for f in FPS:
    ps = [p for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    if len(ps) >= 12 and min(pcbnew.ToMM(min(p.GetSize().x, p.GetSize().y)) for p in ps) <= 0.3:
        FINE.add(f.GetReference())
def free(x, y, r, own):
    for (x0, y0, x1, y1, p) in obst:
        if p is own: continue
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        keep = 1.2 if (p.GetParentFootprint().GetReference() in FINE and p.GetParentFootprint() is not own.GetParentFootprint()) else 0.2
        if math.hypot(dx, dy) < r + keep: return False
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
def seg_clear(x, y, own):
    # a 0.15 mm lead point clear of every other-net pad (0.16 mm)
    for (a0, b0, a1, b1, p) in obst:
        if p is own or p.GetNetname() == own.GetNetname(): continue
        dx = max(a0 - x, 0, x - a1); dy = max(b0 - y, 0, y - b1)
        if math.hypot(dx, dy) < 0.075 + 0.16: return False
    return True
count = miss = 0
for f in FPS:
    fc = f.GetPosition()
    for p in f.Pads():
        if p.GetNetname() not in PLANES or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        if p.GetNetname() != 'GND' and plane_of(p) != p.GetNetname():
            continue     # +5V pad over the +3V3 island, or a +3V3 pad outside it: leave it to the router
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
        if f.GetReference() in FINE and p.GetNetname() != 'GND' and min(w_, h_) <= 0.3:
            # fine-pitch supply pin: a thin lead straight out of the pin row (no room to angle between
            # the neighbours), via a little way out where the leads have spread
            ux, uy = (1 if px > cxm else -1, 0) if abs(px - cxm) > abs(py - cym) else (0, 1 if py > cym else -1)
            for extra in (1.6, 2.0, 1.2, 2.5, 0.9):
                vx, vy = px + (sz + extra) * ux, py + (sz + extra) * uy
                lead_ok = all(seg_clear(px + (sz + 0.1 + k * 0.1) * ux, py + (sz + 0.1 + k * 0.1) * uy, p)
                              for k in range(int(extra / 0.1)))
                if lead_ok and free(vx, vy, VIA_D / 2, p) and plane_at(vx, vy) == p.GetNetname():
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(vx), MM(vy)))
                    v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DR)); v.SetNet(p.GetNet()); b.Add(v)
                    t = pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(v.GetPosition())
                    t.SetWidth(MM(0.15)); t.SetLayer(layer); t.SetNet(p.GetNet()); t.SetLocked(True); b.Add(t)
                    vias.append((vx, vy)); done = True; break
            count += done; miss += (not done)
            if not done:
                print('no fanout for', f.GetReference(), p.GetNumber())
            continue
        for dist in (sz + 0.75, sz + 1.0, sz + 1.4, sz + 1.9, sz + 2.5):
            for da in (0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180):
                a = base + math.radians(da)
                vx, vy = px + dist * math.cos(a), py + dist * math.sin(a)
                if free(vx, vy, VIA_D / 2, p) and seg_free(px, py, vx, vy, p, p.GetNetname()) and \
                        (p.GetNetname() == 'GND' or plane_at(vx, vy) == p.GetNetname()):
                    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(vx), MM(vy)))
                    v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DR)); v.SetNet(p.GetNet()); b.Add(v)
                    t = pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(v.GetPosition())
                    t.SetWidth(MM(TW)); t.SetLayer(layer); t.SetNet(p.GetNet()); b.Add(t)
                    vias.append((vx, vy)); done = True; break
            if done: break
        count += done; miss += (not done)
        if not done:
            # a QFN ground pin with no room for a via: join it to the part's own ground exposed pad
            ep = [q for q in f.Pads() if q.GetNetname() == p.GetNetname() and q is not p and
                  pcbnew.ToMM(min(q.GetSize().x, q.GetSize().y)) > 1.5]
            if ep:
                e = ep[0]; bb = e.GetBoundingBox()
                ex = min(max(p.GetPosition().x, bb.GetLeft() + MM(0.2)), bb.GetRight() - MM(0.2))
                ey = min(max(p.GetPosition().y, bb.GetTop() + MM(0.2)), bb.GetBottom() - MM(0.2))
                t = pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(pcbnew.VECTOR2I(ex, ey))
                t.SetWidth(MM(min(pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)) * 0.9)); t.SetLayer(f.GetLayer()); t.SetNet(p.GetNet()); b.Add(t)
                done = True; count += 1; miss -= 1
                print('joined', f.GetReference(), p.GetNumber(), 'to its exposed pad')
            else:
                print('no fanout for', f.GetReference(), p.GetNumber())
print('fanned out', count, 'missed', miss)

# Staggered escape stubs on the RP2040's signal pins: every pin gets a short straight lead out of the
# pin row, alternately 0.4 and 1.2 mm past the pad (shorter where a cap is in the way), locked, so no route can jog into a neighbour's lane
# and the lead ends are 0.8 mm apart instead of 0.4.
stubs = 0
u7 = [f for f in FPS if f.GetReference() == 'U7'][0]
c7 = u7.GetPosition()
bb7 = u7.GetBoundingBox(); bb7.Inflate(MM(3))
near = [o for f in FPS for o in f.Pads() if bb7.Intersects(o.GetBoundingBox())] + \
       [t for t in b.GetTracks() if bb7.Intersects(t.GetBoundingBox())]
side_pads = {}
for p in u7.Pads():
    n = p.GetNetname()
    if not n or n in PLANES or min(p.GetSize().x, p.GetSize().y) > MM(0.5):
        continue
    d = p.GetPosition() - c7
    if abs(d.x) > abs(d.y):
        ux, uy = (1 if d.x > 0 else -1), 0
    else:
        ux, uy = 0, (1 if d.y > 0 else -1)
    side_pads.setdefault((ux, uy), []).append(p)
for (ux, uy), ps in side_pads.items():
    ps.sort(key=lambda p: (p.GetPosition().x, p.GetPosition().y))
    for p in ps:
        # index along the row on the 0.4 mm grid, so alternate pins alternate lengths
        along = p.GetPosition().y if ux else p.GetPosition().x
        k = int(round(pcbnew.ToMM(along - (c7.y if ux else c7.x)) / 0.4))
        half = pcbnew.ToMM(max(p.GetSize().x, p.GetSize().y)) / 2
        for extra in ((1.2, 0.4) if k % 2 else (0.4,)):
            L = half + extra
            e = pcbnew.VECTOR2I(p.GetPosition().x + MM(L * ux), p.GetPosition().y + MM(L * uy))
            t = pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(e); t.SetWidth(MM(0.15))
            t.SetLayer(pcbnew.B_Cu); t.SetNet(p.GetNet()); t.SetLocked(True)
            sh = t.GetEffectiveShape(pcbnew.B_Cu)
            if any(o.GetNetCode() != p.GetNetCode() and o.IsOnLayer(pcbnew.B_Cu) and
                   o.GetEffectiveShape(pcbnew.B_Cu).Collide(sh, MM(0.16)) for o in near):
                continue
            b.Add(t); stubs += 1; break
print('escape stubs', stubs)

# Bridge neighbouring same-net pins of a part (e.g. the charger's paired VBAT / SW / PMID pins): the
# autorouter can't fit its track between them, so give it one connected pad group instead.
bridges = 0
for f in FPS:
    pads = [p for p in f.Pads() if p.GetNetname() and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    for i, p in enumerate(pads):
        for q in pads[i + 1:]:
            if q.GetNetname() != p.GetNetname(): continue
            if p.GetNumber() == q.GetNumber(): continue
            d = pcbnew.ToMM((p.GetPosition() - q.GetPosition()).EuclideanNorm())
            w = min(pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y), pcbnew.ToMM(q.GetSize().x), pcbnew.ToMM(q.GetSize().y))
            if d > 0.81 or d < 0.3 or w > 0.7: continue
            dx = abs(pcbnew.ToMM(p.GetPosition().x - q.GetPosition().x)); dy = abs(pcbnew.ToMM(p.GetPosition().y - q.GetPosition().y))
            if min(dx, dy) > 0.01: continue   # same row only
            t = pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(q.GetPosition())
            t.SetWidth(MM(w * 0.9)); t.SetLayer(f.GetLayer())   # the part's own copper side
            t.SetNet(p.GetNet()); b.Add(t); bridges += 1
print('bridged', bridges, 'pin pairs')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
