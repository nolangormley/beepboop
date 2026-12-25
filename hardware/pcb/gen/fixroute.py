"""Finish the connections the autorouter left open, with a small grid A* router on F.Cu / B.Cu, and
on In2 (the +5V pour, which refills around the few tracks put there) when the outer layers are full.

usage: fixroute.py board.kicad_pcb drc.rpt [--rip]
Reads the "unconnected_items" pairs from a KiCad DRC report, routes each pair (0.15 mm grid, vias
allowed, KiCad's clearances plus a margin), and saves the board.  Outer GND pours are ignored while
routing and must be refilled afterwards (gen/finish.py does this).  Prints what it could not route. With --rip, a connection that has no path lifts the signal tracks
in its way (at most three nets), routes, and re-routes the lifted pieces; if any of them fails,
everything is put back.
"""
import heapq, itertools, math, re, sys, time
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


def plane_ok(net, x, y):
    """Is (x, y) over a plane of this net (GND: In1 everywhere; +5V / +3V3: their In2 zones)?"""
    if net == 'GND':
        return True
    p = pcbnew.VECTOR2I(MM(x), MM(y))
    zs = sorted([z for z in b.Zones() if z.GetLayer() == pcbnew.In2_Cu and not z.GetIsRuleArea() and z.Outline().Contains(p)],
                key=lambda z: -z.GetAssignedPriority())
    if not zs or zs[0].GetNetname() != net:
        return False
    return all(zs[0].Outline().Contains(pcbnew.VECTOR2I(MM(x + dx), MM(y + dy))) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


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
        if s in goals or (plane and g >= 0.7 and not vblk[s[1], s[2]] and plane_ok(net, x0 + s[2] * G, y0 + s[1] * G)):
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


LIFT_MAX = 6
DEADLINE = [float('inf')]   # per-connection time budget for the rip-up searches
GRAVE = []      # removed items must outlive the board save (SWIG ownership)
PROTECTED.add('+1V1')


def key(v):
    return (v.x, v.y)


def pad_end(p):
    lay = [pcbnew.F_Cu, pcbnew.B_Cu] if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else \
          [pcbnew.B_Cu if p.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu]
    return (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), lay, p.GetNetname())


def route_net(net, w=0.15):
    """Route a whole net from scratch, pad to nearest connected pad. Returns the new items or None."""
    pads = [p for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()) for p in f.Pads() if p.GetNetname() == net]
    tree, rest, made = pads[:1], pads[1:], []
    while rest:
        x, y = min(((x, y) for x in tree for y in rest), key=lambda xy: (xy[0].GetPosition() - xy[1].GetPosition()).EuclideanNorm())
        r = route(pad_end(y), pad_end(x), net, w) or route(pad_end(y), pad_end(x), net, 0.127, CLR=0.152, MARGIN=25.0)
        if not r:
            for m in made:
                b.Remove(m); GRAVE.append(m)
            return None
        made += r; tree.append(y); rest.remove(y)
    return made


def try_rip(a, c, net, w):
    """Find the path that ignores other signal tracks, lift the nets in its way (whole nets, at most
    six), route this connection, then route each lifted net again from scratch.  All or nothing."""
    made = route(a, c, net, w, probe=True)
    if not made:
        print('  no path even through other signals'); return None
    names = set()
    for t in list(b.GetTracks()):
        if t.Type() != pcbnew.PCB_TRACE_T or t.GetNetname() in PROTECTED or t.GetNetname() == net:
            continue
        for m in made:
            layers = [l for l in LAYERS if m.IsOnLayer(l) and t.IsOnLayer(l)]
            if any(t.GetEffectiveShape(l).Collide(m.GetEffectiveShape(l), MM(CLR + 0.05)) for l in layers):
                names.add(t.GetNetname()); break
    if not names or len(names) > LIFT_MAX:
        print('  in the way:', sorted(names)); return None
    victims = [t for t in b.GetTracks() if t.GetNetname() in names]
    for t in victims:
        b.Remove(t)
    added = []
    def clear():
        for x in added:
            b.Remove(x); GRAVE.append(x)
        del added[:]
    # route the connection and the lifted nets again; the order matters where they share a pin row,
    # so try every order (first the connection itself) while there are only a few of them
    orders = [[None] + sorted(names)]
    S = sorted(names)
    if len(S) <= 3:
        orders += [list(o) for o in itertools.permutations([None] + S) if list(o) != orders[0]]
    else:
        orders += [S + [None], S[::-1] + [None]] + [[n, None] + [m for m in S if m != n] for n in S]
    for order in orders:
        if time.time() > DEADLINE[0]:
            print('  out of time'); break
        why = None
        for n in order:
            r = route(a, c, net, w) if n is None else route_net(n)
            if not r:
                why = 'no path after lifting' if n is None else 'could not re-route lifted ' + n
                break
            added += r
        if why is None:
            GRAVE.extend(victims)
            return sorted(names)
        print('  ' + why, [n or net for n in order])
        clear()
    for t in victims:
        b.Add(t)
    return None


def pieces(net):
    """The separate copper pieces of a signal net: lists of anchors (x, y, layers, net) per piece."""
    pads = [p for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()) for p in f.Pads() if p.GetNetname() == net]
    tr = [t for t in b.GetTracks() if t.GetNetname() == net]
    par = list(range(len(pads) + len(tr)))
    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    def join(i, j):
        par[find(i)] = find(j)
    ends = {}      # (x, y, layer) -> item index
    for k, t in enumerate(tr):
        i = len(pads) + k
        if t.Type() == pcbnew.PCB_VIA_T:
            for l in LAYERS + (pcbnew.In1_Cu,):
                ends.setdefault((t.GetPosition().x, t.GetPosition().y, l), []).append(i)
        else:
            for e in (t.GetStart(), t.GetEnd()):
                ends.setdefault((e.x, e.y, t.GetLayer()), []).append(i)
            for pi, p in enumerate(pads):
                if p.IsOnLayer(t.GetLayer()) and (p.HitTest(t.GetStart()) or p.HitTest(t.GetEnd())):
                    join(pi, i)
    for lst in ends.values():
        for i in lst[1:]:
            join(lst[0], i)
    groups = {}
    for pi, p in enumerate(pads):
        groups.setdefault(find(pi), []).append(pad_end(p))
    for k, t in enumerate(tr):
        if t.Type() == pcbnew.PCB_VIA_T:
            continue
        g = groups.setdefault(find(len(pads) + k), [])
        for e in (t.GetStart(), t.GetEnd()):
            if len(ends[(e.x, e.y, t.GetLayer())]) == 1:      # a loose end
                g.append((pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), [t.GetLayer()], net))
    return [g for g in groups.values() if g]


def reconnect(net, w=0.15):
    """Join the pieces of a net that lost some tracks, nearest loose ends first. Returns new items or None."""
    made = []
    for _ in range(20):
        if time.time() > DEADLINE[0]:
            break
        ps = pieces(net)
        if len(ps) < 2:
            return made
        best = min(((math.hypot(x[0] - y[0], x[1] - y[1]), x, y) for i, p in enumerate(ps) for q in ps[i + 1:]
                    for x in p for y in q), key=lambda t: t[0])
        r = route(best[1], best[2], net, w) or route(best[1], best[2], net, 0.127, CLR=0.152)
        if not r:
            for m in made:
                b.Remove(m); GRAVE.append(m)
            return None
        made += r
    for m in made:          # out of time or tries: take back what was added
        b.Remove(m); GRAVE.append(m)
    return None


def try_rip_local(a, c, net, w, grow=2.0):
    """Like try_rip, but lift only the other nets' tracks near the blocked part of the path, then join
    their loose ends again."""
    made = route(a, c, net, w, probe=True)
    if not made:
        return None
    hit = []
    for t in list(b.GetTracks()):
        if t.Type() != pcbnew.PCB_TRACE_T or t.GetNetname() in PROTECTED or t.GetNetname() == net:
            continue
        for m in made:
            layers = [l for l in LAYERS if m.IsOnLayer(l) and t.IsOnLayer(l)]
            if any(t.GetEffectiveShape(l).Collide(m.GetEffectiveShape(l), MM(CLR + 0.05)) for l in layers):
                hit.append(t); break
    if not hit:
        return None
    win = hit[0].GetBoundingBox()
    for t in hit[1:]:
        win.Merge(t.GetBoundingBox())
    win.Inflate(MM(grow))
    names = sorted({t.GetNetname() for t in hit})
    victims = [t for t in b.GetTracks() if t.GetNetname() in names and t.GetBoundingBox().Intersects(win)]
    for t in victims:
        b.Remove(t)
    added = []
    for order in [[None] + names, names + [None]] + [[n, None] + [m for m in names if m != n] for n in names]:
        if time.time() > DEADLINE[0]:
            print('  out of time'); break
        ok = True
        for n in order:
            r = route(a, c, net, w) if n is None else reconnect(n)
            if r is None or r is False:
                print('  local: failed at', n or net, [n or net for n in order]); ok = False; break
            added += r
        if ok:
            GRAVE.extend(victims)
            return names
        for x in added:
            b.Remove(x); GRAVE.append(x)
        added = []
    for t in victims:
        b.Add(t)
    return None


if __name__ == '__main__':
    load(sys.argv[1], sys.argv[2])
    ok = bad = 0
    for a, c in parse_pairs():
        net = a[3] or c[3]
        w = WIDTH.get(net, 0.15)
        DEADLINE[0] = time.time() + 300
        if route(a, c, net, w) or route(a, c, net, 0.127, CLR=0.152, MARGIN=25.0):
            ok += 1; print('routed', net)
            continue
        ripped = try_rip(a, c, net, w) if '--rip' in sys.argv else None
        if ripped is None and '--rip' in sys.argv:
            ripped = try_rip(a, c, net, 0.127)
        if ripped is None and '--rip' in sys.argv:
            ripped = try_rip_local(a, c, net, w) or try_rip_local(a, c, net, w, grow=4.0)
        if not ripped and net in ('+3V3', '+5V'):
            # a supply pin with no surface path: drop it to its In2 plane with a via instead
            for e in (a, c):     # each end to the plane: the plane then joins them
                if e[2] != [pcbnew.F_Cu, pcbnew.B_Cu] and plane_ok(net, e[0], e[1]) and route(e, None, net, w):
                    ripped = ['(via to its plane)']
        if not ripped and net not in PROTECTED:
            # last resort: let the path use In1 (the ground plane) too, at a high cost, so it only takes
            # the short hop it can't find elsewhere; the plane refills around it
            keep = LAYERS, LAYER_COST, NL
            LAYERS, LAYER_COST, NL = LAYERS + (pcbnew.In1_Cu,), LAYER_COST + (8.0,), NL + 1
            try:
                r = route(a, c, net, w) or route(c, a, net, w)
            finally:
                LAYERS, LAYER_COST, NL = keep
            if r:
                n1 = sum(t.GetLength() for t in r if t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() == pcbnew.In1_Cu)
                ripped = ['(%.1f mm of it on the In1 ground plane)' % pcbnew.ToMM(n1)]
        if ripped:
            ok += 1; print('routed', net, 'by moving', ', '.join(ripped))
        else:
            bad += 1; print('FAILED', net, a[:2], c[:2] if c else 'its plane')
    print('fixroute: routed', ok, 'failed', bad)
    pcbnew.SaveBoard(sys.argv[1], b)
