"""A two-layer grid maze router for the machine node's board. Reads the geometry export.py dumps, routes every
net that isn't finished, and writes the tracks and vias as JSON for apply.py.

- Grid: 0.1 mm cells, two layers (F, B), eight directions on a layer, vias between them.
- Each net is routed with its class's width; other nets' copper is grown by the clearance (plus a margin for the
  grid) to give the cells it can't use. Low-voltage nets also keep 6 mm (plus margin) from all mains copper on
  both layers. Edge.Cuts (outline, slots, cut-outs), holes and rule areas are kept clear.
- A net is joined up one piece at a time: A* from everything already connected to the nearest piece not yet
  connected, with a small cost for each turn, so that tracks run straight.
- The current sensor's small signals are routed first, and later tracks (but ground's) keep 1 mm from them.

    python3 router.py geom.json routes.json      (needs numpy; takes about three minutes)

Written for this board: its extent (X0..Y1), the RDM6300's cut-out, and the mains and power nets are set below.
"""

import heapq
import json
import math
import sys

import numpy as np

G = 0.1  # grid, mm
X0, Y0, X1, Y1 = 44.0, 69.0, 128.0, 129.0
NX, NY = int(round((X1 - X0) / G)) + 1, int(round((Y1 - Y0) / G)) + 1
CLR = 0.2  # copper clearance
MARGIN = 0.08  # extra, for the grid
EDGE = 0.5  # copper to board edge
HOLE = 0.25  # copper to hole
VIA_D, VIA_DRILL = 0.6, 0.3
MAINS = {"/L_IN", "/L_PSU", "/L_LOAD", "/N", "unconnected-(K1-Pad4)"}
POWER = {"+5V", "GND", "+3V3", "/RELAY_COIL"}
ISO = 6.0  # mains to low voltage
VIA_COST = 2.5  # mm
BOTTOM = 1.15  # cost per mm on the bottom layer
SENSITIVE = ["/CT", "/OA_INN", "/FILT", "/CURRENT"]  # the current sensor's small signals: routed first, and
HALO = 1.0  # kept this far from every later track but ground's

geom = json.load(open(sys.argv[1]))
xs = X0 + G * np.arange(NX)
ys = Y0 + G * np.arange(NY)
XX, YY = np.meshgrid(xs, ys, indexing="ij")  # [ix, iy]


def width(net):
    return 0.5 if net in POWER else 0.25


def cells_box(x0, y0, x1, y1):
    i0 = max(0, int(math.floor((x0 - X0) / G)))
    i1 = min(NX, int(math.ceil((x1 - X0) / G)) + 1)
    j0 = max(0, int(math.floor((y0 - Y0) / G)))
    j1 = min(NY, int(math.ceil((y1 - Y0) / G)) + 1)
    return slice(i0, i1), slice(j0, j1)


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = np.zeros_like(px) if L == 0 else np.clip(((px - ax) * dx + (py - ay) * dy) / L, 0, 1)
    return np.hypot(px - ax - t * dx, py - ay - t * dy)


def mark_capsule(mask, a, b, r):
    si, sj = cells_box(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
    d = seg_dist(XX[si, sj], YY[si, sj], a, b)
    mask[si, sj] |= d <= r


def mark_poly(mask, poly, grow=0.0):
    """Cells whose centre is inside poly, or within grow of its edges."""
    p = np.array(poly)
    si, sj = cells_box(p[:, 0].min() - grow, p[:, 1].min() - grow, p[:, 0].max() + grow, p[:, 1].max() + grow)
    px, py = XX[si, sj], YY[si, sj]
    inside = np.zeros(px.shape, bool)
    n = len(p)
    for k in range(n):
        x1, y1 = p[k]
        x2, y2 = p[(k + 1) % n]
        cond = (y1 > py) != (y2 > py)
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
        inside ^= cond & (px < xint)
    if grow > 0:
        for k in range(n):
            inside |= seg_dist(px, py, p[k], p[(k + 1) % n]) <= grow
    mask[si, sj] |= inside


def dilate(mask, r):
    """Grow a [NX, NY] mask by r mm (a disc)."""
    R = int(math.ceil(r / G))
    out = mask.copy()
    for di in range(-R, R + 1):
        for dj in range(-R, R + 1):
            if di == 0 and dj == 0 or (di * di + dj * dj) * G * G > r * r:
                continue
            src = mask[max(0, -di) : NX - max(0, di), max(0, -dj) : NY - max(0, dj)]
            out[max(0, di) : NX - max(0, -di), max(0, dj) : NY - max(0, -dj)] |= src
    return out


# --- Copper, by net and layer -----------------------------------------------------------------------------------
nets = sorted(
    {p["net"] for p in geom["pads"] if p["net"] and not p["net"].startswith("unconnected")}
    | {t["net"] for t in geom["tracks"]}
)
NID = {n: i + 1 for i, n in enumerate(nets)}
NID["unconnected-(K1-Pad4)"] = len(NID) + 1
copper = {}  # net -> [mask F, mask B]


def cmask(net):
    if net not in copper:
        copper[net] = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]
    return copper[net]


pad_cells = []  # (net, ref, num, [maskF or None, maskB or None])
for p in geom["pads"]:
    net = p["net"]
    if not net:
        continue
    ms = [None, None]
    for li, L in enumerate("FB"):
        if L in p["polys"]:
            m = np.zeros((NX, NY), bool)
            mark_poly(m, p["polys"][L])
            ms[li] = m
            cmask(net)[li] |= m
    pad_cells.append((net, p["ref"], p["num"], ms, p["x"], p["y"]))
for t in geom["tracks"]:
    mark_capsule(cmask(t["net"])[0 if t["layer"] == "F" else 1], t["a"], t["b"], t["w"] / 2)
for v in geom["vias"]:
    for li in (0, 1):
        mark_capsule(cmask(v["net"])[li], (v["x"], v["y"]), (v["x"], v["y"]), v["d"] / 2)

# --- Fixed obstacles ----------------------------------------------------------------------------------------------
edge_lines = np.zeros((NX, NY), bool)  # the Edge.Cuts lines themselves (thin)
for e in geom["edges"]:
    mark_capsule(edge_lines, e["a"], e["b"], G * 0.75)
cutout = np.zeros((NX, NY), bool)
mark_poly(cutout, [(61.59, 100.15), (68.99, 100.15), (68.99, 108.35), (61.59, 108.35)])  # the RDM's plug
outside = (XX < 44.0) | (XX > 128.0) | (YY < 69.0) | (YY > 129.0)
holes = np.zeros((NX, NY), bool)
for h in geom["holes"]:
    mark_capsule(holes, (h["x"], h["y"]), (h["x"], h["y"]), h["d"] / 2)
keep_tracks = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]
keep_vias = np.zeros((NX, NY), bool)
for k in geom["keepouts"]:
    m = np.zeros((NX, NY), bool)
    mark_poly(m, k["poly"])
    if k["tracks"]:
        for li, L in enumerate("FB"):
            if L in k["layers"]:
                keep_tracks[li] |= m
    if k["vias"]:
        keep_vias |= m

mains_cu = np.zeros((NX, NY), bool)
for n in MAINS:
    if n in copper:
        mains_cu |= copper[n][0] | copper[n][1]

_static = {}


def static(h):
    """Cells a track of half-width h can't use, whatever the net (per layer), and where a via can't go."""
    if h not in _static:
        base = dilate(edge_lines | cutout, EDGE + h + MARGIN) | dilate(holes, HOLE + h + MARGIN) | outside
        lv = dilate(mains_cu, ISO + h + MARGIN)
        _static[h] = (base, lv)
    return _static[h]


via_base = (
    dilate(edge_lines | cutout, EDGE + VIA_D / 2 + MARGIN)
    | dilate(holes, HOLE + VIA_D / 2 + MARGIN)
    | outside
    | dilate(keep_vias, VIA_D / 2 + MARGIN)
)
via_lv = dilate(mains_cu, ISO + VIA_D / 2 + MARGIN)

# --- Routing ----------------------------------------------------------------------------------------------------
N8 = [
    (1, 0, 1.0),
    (-1, 0, 1.0),
    (0, 1, 1.0),
    (0, -1, 1.0),
    (1, 1, math.sqrt(2)),
    (1, -1, math.sqrt(2)),
    (-1, 1, math.sqrt(2)),
    (-1, -1, math.sqrt(2)),
]
TURN_COST = 0.15  # mm per 45 degrees of turn: straight runs, few corners


def _ang(d):
    return math.degrees(math.atan2(d[1], d[0]))


TURN = [[None] * 8 for _ in range(8)]
for a in range(8):
    for b_ in range(8):
        diff = abs((_ang(N8[a]) - _ang(N8[b_]) + 180) % 360 - 180)
        TURN[a][b_] = None if diff > 90.1 else TURN_COST * diff / 45
copper_skip = {}
halo = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]


def components(net):
    """Connected pieces of a net's copper: list of (maskF, maskB). Layers join through THT pads and vias."""
    F, B = copper[net]
    seen = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]
    comps = []
    for li0 in (0, 1):
        src = copper[net][li0]
        for i, j in zip(*np.nonzero(src & ~seen[li0]), strict=False):
            if seen[li0][i, j]:
                continue
            comp = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]
            stack = [(li0, i, j)]
            seen[li0][i, j] = True
            while stack:
                ly, a, c = stack.pop()
                comp[ly][a, c] = True
                for da, dc, _ in N8[:4]:
                    na, nc = a + da, c + dc
                    if 0 <= na < NX and 0 <= nc < NY and copper[net][ly][na, nc] and not seen[ly][na, nc]:
                        seen[ly][na, nc] = True
                        stack.append((ly, na, nc))
                o = 1 - ly
                if joins[net][a, c] and copper[net][o][a, c] and not seen[o][a, c]:
                    seen[o][a, c] = True
                    stack.append((o, a, c))
            comps.append(comp)
    return comps


joins = {}  # net -> cells where the layers are joined (THT pads, vias)
for net, _ref, _num, ms, _x, _y in pad_cells:
    if ms[0] is not None and ms[1] is not None:
        joins.setdefault(net, np.zeros((NX, NY), bool))
        joins[net] |= ms[0] & ms[1]
for v in geom["vias"]:
    joins.setdefault(v["net"], np.zeros((NX, NY), bool))
    mark_capsule(joins[v["net"]], (v["x"], v["y"]), (v["x"], v["y"]), v["d"] / 2)
for n in copper:
    joins.setdefault(n, np.zeros((NX, NY), bool))


def route_net(net, out):
    h = width(net) / 2
    base, lv = static(h)
    others = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]
    for n2, (F, B) in copper.items():
        if n2 != net:
            others[0] |= F
            others[1] |= B
    blocked = []
    for li in (0, 1):
        m = dilate(others[li], CLR + h + MARGIN) | base | dilate(keep_tracks[li], h + MARGIN)
        if net != "GND" and net not in SENSITIVE:
            m |= dilate(halo[li], HALO + h)
        if net not in MAINS:
            m |= lv
        m &= ~copper[net][li]  # its own copper is always usable
        blocked.append(m)
    viaok = ~(
        dilate(others[0] | others[1], CLR + VIA_D / 2 + MARGIN) | via_base | (via_lv if net not in MAINS else False)
    )
    viaok &= ~blocked[0] & ~blocked[1]
    # SMD pads are on F only; nothing to do: B has no copper there.
    while True:
        comps = components(net)
        if len(comps) <= 1:
            break
        # from the first piece to the nearest other
        src = comps[0]
        tgt = [np.zeros((NX, NY), bool), np.zeros((NX, NY), bool)]
        for c in comps[1:]:
            tgt[0] |= c[0]
            tgt[1] |= c[1]
        tpts = np.argwhere(tgt[0] | tgt[1])
        tc = tpts[:: max(1, len(tpts) // 200)]

        def heur(i, j, tc=tc):
            return float(np.min(np.hypot(tc[:, 0] - i, tc[:, 1] - j))) * G * 0.999

        dist = {}
        prev = {}
        pq = []
        for li in (0, 1):
            # start from the piece's boundary cells only, to keep the queue small
            m = src[li]
            inner = m.copy()
            inner[1:, :] &= m[:-1, :]
            inner[:-1, :] &= m[1:, :]
            inner[:, 1:] &= m[:, :-1]
            inner[:, :-1] &= m[:, 1:]
            for i, j in np.argwhere(m & ~inner):
                k = (li, int(i), int(j), 8)
                dist[k] = 0.0
                heapq.heappush(pq, (heur(i, j), 0.0, k))
        end = None
        hc = {}
        while pq:
            f, d, k = heapq.heappop(pq)
            if d > dist.get(k, 1e18):
                continue
            li, i, j, d0 = k
            if tgt[li][i, j] and not src[li][i, j]:
                end = k
                break
            cands = []
            for di_, (di, dj, c) in enumerate(N8):
                ni, nj = i + di, j + dj
                if not (0 <= ni < NX and 0 <= nj < NY) or blocked[li][ni, nj]:
                    continue
                if di and dj and (blocked[li][i + di, j] or blocked[li][i, j + dj]):
                    continue
                turn = 0.0 if d0 == 8 else TURN[d0][di_]
                if turn is None:
                    continue
                cands.append(((li, ni, nj, di_), c * G * (BOTTOM if li else 1.0) + turn))
            if viaok[i, j]:
                cands.append(((1 - li, i, j, 8), VIA_COST))
            for k2, c in cands:
                nd = d + c
                if nd < dist.get(k2, 1e18):
                    dist[k2] = nd
                    prev[k2] = k
                    if (k2[1], k2[2]) not in hc:  # heuristic per cell
                        hc[(k2[1], k2[2])] = heur(k2[1], k2[2])
                    heapq.heappush(pq, (nd + hc[(k2[1], k2[2])], nd, k2))
        if end is None:
            names = [
                f"{ref}.{num}"
                for n_, ref, num, ms, x, y in pad_cells
                if n_ == net and any(ms[k] is not None and (ms[k] & src[k]).any() for k in (0, 1))
            ]
            print("  FAILED to reach the rest of", net, "from", names[:6], file=sys.stderr)
            # leave this piece out and carry on with the others
            copper_skip.setdefault(net, []).append(src)
            return False
        path = [end]
        while path[-1] in prev:
            path.append(prev[path[-1]])
        path.reverse()
        # to segments and vias
        segs, vias = [], []
        run = [path[0]]
        for a, c in zip(path, path[1:], strict=False):
            if a[0] != c[0]:  # a via
                vias.append((X0 + a[1] * G, Y0 + a[2] * G))
                if len(run) > 1:
                    segs.append((run[0][0], run[0], run[-1]))
                run = [c]
                continue
            if len(run) >= 2:
                d0 = (run[-1][1] - run[-2][1], run[-1][2] - run[-2][2])
                d1 = (c[1] - a[1], c[2] - a[2])
                if d0 != d1:
                    segs.append((run[0][0], run[0], run[-1]))
                    run = [run[-1]]
            run.append(c)
        if len(run) > 1:
            segs.append((run[0][0], run[0], run[-1]))
        for li, a, c in segs:
            A = (X0 + a[1] * G, Y0 + a[2] * G)
            C = (X0 + c[1] * G, Y0 + c[2] * G)
            out["tracks"].append({"net": net, "layer": "FB"[li], "w": width(net), "a": A, "b": C})
            mark_capsule(copper[net][li], A, C, h)
        for v in vias:
            out["vias"].append({"net": net, "x": v[0], "y": v[1], "d": VIA_D, "drill": VIA_DRILL})
            for li in (0, 1):
                mark_capsule(copper[net][li], v, v, VIA_D / 2)
            mark_capsule(joins[net], v, v, VIA_D / 2)
            # a via blocks other nets' vias too: handled through copper next time
    return True


order = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
todo = [n for n in nets if n not in MAINS and len(components(n)) > 1]


def span(n):
    pts = [(x, y) for net, ref, num, ms, x, y in pad_cells if net == n]
    xs_ = [p[0] for p in pts]
    ys_ = [p[1] for p in pts]
    return (max(xs_) - min(xs_)) + (max(ys_) - min(ys_))


if order:
    todo = [n for n in order if n in todo] + [n for n in todo if n not in order]
else:
    todo.sort(key=lambda n: (0 if n in SENSITIVE else 1 if n in POWER else 2, -span(n) if n in POWER else span(n)))
out = {"tracks": [], "vias": [], "failed": []}
for n in todo:
    print("routing", n, file=sys.stderr)
    if not route_net(n, out):
        out["failed"].append(n)
    if n in SENSITIVE:  # its tracks (not its pads) get the halo
        for tr in out["tracks"]:
            if tr["net"] == n:
                mark_capsule(halo[0 if tr["layer"] == "F" else 1], tr["a"], tr["b"], tr["w"] / 2)
json.dump(out, open(sys.argv[2], "w"))
print("tracks", len(out["tracks"]), "vias", len(out["vias"]), "failed", out["failed"])
