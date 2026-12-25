"""Finish the connections the autorouter left open, with a small grid A* router on F.Cu / B.Cu, and
on In2 (the +5V pour, which refills around the few tracks put there) when the outer layers are full.

usage: fixroute.py board.kicad_pcb drc.rpt [--rip]
Reads the "unconnected_items" pairs from a KiCad DRC report, routes each pair (0.15 mm grid, vias
allowed, KiCad's clearances plus a margin), and saves the board.  Outer GND pours are ignored while
routing and must be refilled afterwards (gen/finish.py does this).  Prints what it could not route. With --rip, a connection that has no path lifts the signal tracks
in its way (at most three nets), routes, and re-routes the lifted pieces; if any of them fails,
everything is put back.
"""
import heapq, math, re, sys
import numpy as np
import pcbnew

MM = pcbnew.FromMM
b = rpt = outline = None


def load(path, report=None):
    global b, rpt, outline
    b = pcbnew.LoadBoard(path)
    rpt = open(report).read() if report else ''
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline)
    return b

G = 0.1                       # grid step, mm
CLR = 0.165                   # copper clearance used here (board rule 0.15)
EDGE = 0.55                   # copper to board edge
VIA_D, VIA_DR = 0.6, 0.3
VIA_COST = 3.0                # in mm of track
SOFT_COST = 15.0              # rip-up probe: cost of crossing another signal's track
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu)   # In2 (+5V pour) only as a last resort, see LAYER_COST
LAYER_COST = (1.0, 1.0, 4.0)
NL = len(LAYERS)
WIDTH = {'SPK_P': 0.3, 'SPK_N': 0.3, 'USB_VBUS': 0.3}   # narrow enough to enter 0.5 mm-pitch pins
MARGIN = 10.0                 # search window around the pair, mm



def items():
    for f in b.GetFootprints():
        for p in f.Pads():
            yield p
    for t in b.GetTracks():
        yield t


def parse_pairs():
    pairs = []
    for blk in rpt.split('\n[')[1:]:
        if not blk.startswith('unconnected_items'):
            continue
        pts = re.findall(r'@\(([-\d.]+) mm, ([-\d.]+) mm\): (.*)', blk)
        if len(pts) != 2:
            continue
        ends = []
        for x, y, desc in pts[:2]:
            m = re.search(r'\[([^\]]+)\]', desc)
            net = m.group(1) if m else None
            if 'Zone' in desc:
                ends.append(None); continue
            if 'PTH pad' in desc:
                lay = [pcbnew.F_Cu, pcbnew.B_Cu]
            elif 'on F.Cu' in desc:
                lay = [pcbnew.F_Cu]
            else:
                lay = [pcbnew.B_Cu]
            ends.append((float(x), float(y), lay, net))
        if ends[0] is None and ends[1] is None:
            continue
        if ends[0] is None:
            ends.reverse()
        pairs.append(ends)
    return pairs


def route(a, bpt, net, w, CLR=CLR, MARGIN=MARGIN, probe=False):
    """probe=True: ignore other nets' tracks and vias, and return the path's track objects without adding them."""
    plane = bpt is None          # a pad cut off from its plane: run to the nearest spot with room for a via
    if plane:
        bpt = (a[0], a[1], [], net)
    # grid aligned on the start point, so a fine-pitch pin's escape row lies exactly on the grid
    x0 = a[0] - G * math.ceil((a[0] - min(a[0], bpt[0]) + MARGIN) / G)
    y0 = a[1] - G * math.ceil((a[1] - min(a[1], bpt[1]) + MARGIN) / G)
    x1 = max(a[0], bpt[0]) + MARGIN; y1 = max(a[1], bpt[1]) + MARGIN
    nx, ny = int((x1 - x0) / G) + 1, int((y1 - y0) / G) + 1
    nc = b.FindNet(net).GetNetCode()
    # blocked[l] for a track centre, vblock for a via centre
    blk = np.zeros((NL, ny, nx), bool)
    vblk = np.zeros((ny, nx), bool)
    soft = np.zeros((NL, ny, nx), bool)     # probe: other signal tracks, passable at a cost
    svblk = np.zeros((ny, nx), bool)
    win = pcbnew.BOX2I(pcbnew.VECTOR2I(MM(x0), MM(y0)), pcbnew.VECTOR2L(MM(x1 - x0), MM(y1 - y0)))

    def mark(shape, grid, dist, bb):
        bb = pcbnew.BOX2I(bb.GetOrigin(), bb.GetSize()); bb.Inflate(MM(dist + G))
        i0 = max(0, int((pcbnew.ToMM(bb.GetLeft()) - x0) / G)); i1 = min(nx - 1, int((pcbnew.ToMM(bb.GetRight()) - x0) / G) + 1)
        j0 = max(0, int((pcbnew.ToMM(bb.GetTop()) - y0) / G)); j1 = min(ny - 1, int((pcbnew.ToMM(bb.GetBottom()) - y0) / G) + 1)
        d = MM(dist)
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                if grid[j, i]:
                    continue
                if shape.Collide(pcbnew.VECTOR2I(MM(x0 + i * G), MM(y0 + j * G)), d):
                    grid[j, i] = True

    for it in items():
        bb = it.GetBoundingBox()
        if not bb.Intersects(win):
            continue
        same = it.GetNetCode() == nc and nc > 0
        lift = probe and it.Type() == pcbnew.PCB_TRACE_T and not same and it.GetNetname() not in PROTECTED
        for li, l in enumerate(LAYERS):
            if not it.IsOnLayer(l):
                continue
            if same:
                continue
            sh = it.GetEffectiveShape(l)
            mark(sh, soft[li] if lift else blk[li], CLR + w / 2, bb)
            mark(sh, svblk if lift else vblk, CLR + VIA_D / 2, bb)
        # holes block vias on every layer (and tracks too, for any NPTH)
        if it.Type() == pcbnew.PCB_PAD_T and it.HasHole():
            hs = it.GetEffectiveHoleShape()
            mark(hs, vblk, 0.3 + VIA_DR / 2 + (0 if same else VIA_D / 2 - VIA_DR / 2), bb)   # hole-to-hole 0.25
            if it.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                for li in range(NL):
                    mark(hs, blk[li], 0.3 + w / 2, bb)     # hole clearance rule is 0.25
        if it.Type() == pcbnew.PCB_VIA_T and same:
            mark(it.GetEffectiveShape(pcbnew.F_Cu), vblk, 0.25 + VIA_D / 2 - 0.3, bb)   # no via-on-via
    # board edge: cells outside the outline, grown by the edge clearance
    out = ~np.array([[outline.Contains(pcbnew.VECTOR2I(MM(x0 + i * G), MM(y0 + j * G))) for i in range(nx)] for j in range(ny)])
    def dil(m, r):
        k = int(math.ceil(r / G)); res = m.copy()
        for dj in range(-k, k + 1):
            for di in range(-k, k + 1):
                if di * di + dj * dj > k * k: continue
                res |= np.roll(np.roll(m, dj, 0), di, 1)
        return res
    blk |= dil(out, EDGE + w / 2)[None]
    vblk |= dil(out, EDGE + VIA_D / 2)

    def cell(x, y):
        return int(round((y - y0) / G)), int(round((x - x0) / G))
    sj, si = cell(a[0], a[1]); gj, gi = cell(bpt[0], bpt[1])
    starts = [(LAYERS.index(l), sj, si) for l in a[2]]
    goals = {(LAYERS.index(l), gj, gi) for l in bpt[2]}
    if plane:
        goals = set()
    H = (lambda l, j, i: 0.0) if plane else (lambda l, j, i: math.hypot(j - gj, i - gi) * G)
    pq = [(H(*s), 0.0, s, None) for s in starts]
    came, cost = {}, {s: 0.0 for s in starts}
    moves = [(0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    found = None
    while pq:
        f, g, s, par = heapq.heappop(pq)
        if s in came:
            continue
        came[s] = par
        if s in goals or (plane and g >= 0.7 and not vblk[s[1], s[2]]):
            found = s; break
        l, j, i = s
        for dj, di, c in moves:
            n = (l, j + dj, i + di)
            if not (0 <= n[1] < ny and 0 <= n[2] < nx) or blk[n]:
                continue
            # no diagonal corner-cutting
            if dj and di and (blk[l, j + dj, i] or blk[l, j, i + di]):
                continue
            ng = g + c * G * LAYER_COST[l] + (SOFT_COST if soft[n] and not soft[s] else 0.0)
            if ng < cost.get(n, 1e9):
                cost[n] = ng; heapq.heappush(pq, (ng + H(*n), ng, n, s))
        if not vblk[j, i] and not (probe and svblk[j, i]):
            for l2 in range(NL):
                n = (l2, j, i)
                if l2 == l or blk[n]:
                    continue
                ng = g + VIA_COST
                if ng < cost.get(n, 1e9):
                    cost[n] = ng; heapq.heappush(pq, (ng + H(*n), ng, n, s))
    if not found:
        return False
    path = []
    s = found
    while s is not None:
        path.append(s); s = came[s]
    path.reverse()
    # emit: merge straight runs, vias at layer changes
    netobj = b.FindNet(net)
    made = []
    add = made.append
    def P(j, i):
        return pcbnew.VECTOR2I(MM(x0 + i * G), MM(y0 + j * G))
    run = [path[0]]
    def flush(run):
        if len(run) < 2: return
        pts = [run[0]]
        for k in range(1, len(run) - 1):
            d1 = (run[k][1] - pts[-1][1], run[k][2] - pts[-1][2])
            d2 = (run[k + 1][1] - run[k][1], run[k + 1][2] - run[k][2])
            if d1[0] * d2[1] != d1[1] * d2[0] or (d1[0] * d2[0] + d1[1] * d2[1]) < 0:
                pts.append(run[k])
        pts.append(run[-1])
        for p, q in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(P(p[1], p[2])); t.SetEnd(P(q[1], q[2]))
            t.SetWidth(MM(w)); t.SetLayer(LAYERS[p[0]]); t.SetNet(netobj); add(t)
    for s in path[1:]:
        if s[0] != run[-1][0]:
            flush(run)
            v = pcbnew.PCB_VIA(b); v.SetPosition(P(s[1], s[2])); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DR))
            v.SetNet(netobj); add(v)
            run = [s]
        else:
            run.append(s)
    flush(run)
    if plane:
        s = path[-1]
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(s[1], s[2])); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DR))
        v.SetNet(netobj); add(v)
    # stubs from the grid onto the exact end points
    for (pt, s) in ((a, path[0]),) + (() if plane else ((bpt, path[-1]),)):
        q = P(s[1], s[2]); e = pcbnew.VECTOR2I(MM(pt[0]), MM(pt[1]))
        if (q - e).EuclideanNorm() > MM(0.005):
            t = pcbnew.PCB_TRACK(b); t.SetStart(q); t.SetEnd(e); t.SetWidth(MM(w)); t.SetLayer(LAYERS[s[0]]); t.SetNet(netobj); add(t)
    if probe:
        return made
    for t in made:
        b.Add(t)
    return made


PROTECTED = {'GND', '+5V', '+3V3', 'VBAT', 'BATT_P', 'BATT_N', 'PROT_D', 'BUCK_SW', 'CHG_SW', 'CHG_PMID', 'CHG_SNS', 'USB_VBUS'}


GRAVE = []      # removed items must outlive the board save (SWIG ownership)
PROTECTED.add('+1V1')


def key(v):
    return (v.x, v.y)


def try_rip(a, c, net, w):
    """Find the path that ignores other signal tracks, lift the segments in its way, route this
    connection, then re-route every lifted piece between its two loose ends.  All or nothing."""
    made = route(a, c, net, w, probe=True)
    if not made:
        print('  no path even through other signals'); return None
    victims = []
    for t in list(b.GetTracks()):
        if t.Type() != pcbnew.PCB_TRACE_T or t.GetNetname() in PROTECTED or t.GetNetname() == net:
            continue
        for m in made:
            layers = [l for l in LAYERS if m.IsOnLayer(l) and t.IsOnLayer(l)]
            if any(t.GetEffectiveShape(l).Collide(m.GetEffectiveShape(l), MM(CLR + 0.05)) for l in layers):
                victims.append(t); break
    if not victims or len({t.GetNetname() for t in victims}) > 3:
        print('  in the way:', sorted({t.GetNetname() for t in victims})); return None
    for t in victims:
        b.Remove(t)
    added = []
    def undo():
        for x in added:
            b.Remove(x); GRAVE.append(x)
        for t in victims:
            b.Add(t)
        return None
    r = route(a, c, net, w)
    if not r:
        print('  still no path after lifting', sorted({t.GetNetname() for t in victims})); return undo()
    added += r
    # loose ends of each lifted chain: endpoints used by exactly one lifted segment of that net
    by_net = {}
    for t in victims:
        by_net.setdefault(t.GetNetname(), []).append(t)
    for n, ts in by_net.items():
        cnt = {}
        for t in ts:
            for e in (t.GetStart(), t.GetEnd()):
                cnt[(key(e), t.GetLayer())] = cnt.get((key(e), t.GetLayer()), 0) + 1
        ends = [k for k, v in cnt.items() if v == 1]
        # chains: union segments that share an end point
        parent = {}
        def find(x):
            while parent.setdefault(x, x) != x:
                x = parent[x]
            return x
        for t in ts:
            k1, k2 = (key(t.GetStart()), t.GetLayer()), (key(t.GetEnd()), t.GetLayer())
            parent[find(k1)] = find(k2)
        groups = {}
        for e in ends:
            groups.setdefault(find(e), []).append(e)
        for g in groups.values():
            if len(g) != 2:
                print('  lifted', n, 'has', len(g), 'loose ends'); return undo()
            (p1, l1), (p2, l2) = g
            tw = pcbnew.ToMM(ts[0].GetWidth())
            r = route((pcbnew.ToMM(p1[0]), pcbnew.ToMM(p1[1]), [l1], n), (pcbnew.ToMM(p2[0]), pcbnew.ToMM(p2[1]), [l2], n), n, min(tw, 0.15)) \
                or route((pcbnew.ToMM(p1[0]), pcbnew.ToMM(p1[1]), [l1], n), (pcbnew.ToMM(p2[0]), pcbnew.ToMM(p2[1]), [l2], n), n, 0.127, CLR=0.152, MARGIN=25.0)
            if not r:
                print('  could not re-route lifted', n); return undo()
            added += r
    GRAVE.extend(victims)
    return sorted(by_net)


if __name__ == '__main__':
    load(sys.argv[1], sys.argv[2])
    ok = bad = 0
    for a, c in parse_pairs():
        net = a[3] or c[3]
        w = WIDTH.get(net, 0.15)
        if route(a, c, net, w) or route(a, c, net, 0.127, CLR=0.152, MARGIN=25.0):
            ok += 1; print('routed', net)
            continue
        ripped = try_rip(a, c, net, w) if '--rip' in sys.argv else None
        if ripped is None and '--rip' in sys.argv:
            ripped = try_rip(a, c, net, 0.127)
        if ripped:
            ok += 1; print('routed', net, 'by moving', ', '.join(ripped))
        else:
            bad += 1; print('FAILED', net, a[:2], c[:2])
    print('fixroute: routed', ok, 'failed', bad)
    pcbnew.SaveBoard(sys.argv[1], b)
