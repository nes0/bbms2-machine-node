"""Tidy the front silkscreen so that everything on it can be seen.

1. Footprint outlines are clipped where they run off the board or into a slot or cut-out, or over a pad. Where
   two parts' outlines cross, the larger part's gives way (so small parts keep their polarity marks).
2. Every reference, and each connector's function (its value: L in, Stop, ...), is placed where it is clear of
   pads, outlines, other text, the board's edges and the board-level silk (the logo), and where it will still be
   seen with the modules fitted: not under the ESP32's, the power supply's, the relay's, the CT's or the fuse's
   body, nor a light pipe. A part that is itself under a module (the RFID reader, under the ESP32) gets its label
   beside the module, with an arrow pointing under it. The most hemmed-in first, as near its part as it will go,
   at 1 mm if it fits, else 0.8 mm. The mains connectors' names are turned sideways. Board-level text already on
   the front silk (pin_labels.py's) is kept clear of.

    python3 silk.py IN.kicad_pcb OUT.kicad_pcb

Vias are tented, so text may sit over them, and over tracks and pours.
"""

import math
import sys

import pcbnew

PAD_CLR = 0.12  # silk to a pad (mask opening)
EDGE_CLR = 0.25  # silk to the board's edges, slots and cut-outs
SILK_CLR = 0.12  # silk to silk
SIZES = [(1.0, 0.15), (0.8, 0.12)]  # 0.8 is the board's smallest silk text
LABELLED = ("J",)  # parts whose value is printed too (the connectors)
SIDEWAYS = ("J1", "J2", "J3", "J8")  # whose names are turned 90 degrees (the mains wires' pads)
# Which side of a part its label must go (and it's placed among the first, with the parts under modules): J4's
# (the display's) towards the ESP32, beyond its row of wire colours, leaving the gap between it and J5 to J7 for
# theirs. ('+y': the box's +Y, the board's back edge.)
PREFER = {"J4": "+y"}
# What the fitted modules cover, from above: [x0, y0, x1, y1] in the box's coordinates (X = 100 + x, Y = 100 - y),
# from openscad/layout.scad. A courtyard doesn't do: the ESP32's covers only its sockets, not its board.
SHADOWS_BOX = {
    "U1": (-56.0, -17.9, -27.5, 35.3),  # the ESP32's board, its USB connector at the front
    "PS1": (-23.8, -9.9, 27.2, 13.9),
    "K1": (-10.6, -27.2, 8.6, -11.6),  # the relay's body
    "T1": (0.3, 20.5, 18.5, 30.7),
    "F1": (13.8, -13.8, 23.8, -10.8),  # the fuse's glass
    "pipe1": (-27.2, 22.0, -24.2, 25.0),  # the light pipes' feet, over D2 and D4
    "pipe2": (-27.2, 27.0, -24.2, 30.0),
}


def _k(r):
    return (100 + r[0], 100 - r[3], 100 + r[2], 100 - r[1])


SHADOWS = {k: _k(v) for k, v in SHADOWS_BOX.items()}
ARROW_W = 0.15

mm, MM = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
F = pcbnew.F_SilkS

# --- what silk must keep clear of -------------------------------------------------------------------------------
pads = [p for p in b.GetPads() if p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.F_Mask)]
pad_shapes = [(p, p.GetEffectiveShape(pcbnew.F_Cu), p.GetBoundingBox()) for p in pads]
edges = []  # Edge.Cuts as segments (mm)


def shape_segs(s):
    """A PCB_SHAPE as a list of segments (mm)."""
    t = s.GetShape()
    if t == pcbnew.SHAPE_T_SEGMENT:
        return [(MM(s.GetStart().x), MM(s.GetStart().y), MM(s.GetEnd().x), MM(s.GetEnd().y))]
    if t == pcbnew.SHAPE_T_RECT:
        c = [
            s.GetStart(),
            pcbnew.VECTOR2I(s.GetEnd().x, s.GetStart().y),
            s.GetEnd(),
            pcbnew.VECTOR2I(s.GetStart().x, s.GetEnd().y),
        ]
        return [(MM(c[i].x), MM(c[i].y), MM(c[(i + 1) % 4].x), MM(c[(i + 1) % 4].y)) for i in range(4)]
    if t == pcbnew.SHAPE_T_POLY:
        out = []
        ps = s.GetPolyShape()
        for k in range(ps.OutlineCount()):
            o = ps.Outline(k)
            n = o.PointCount()
            for i in range(n):
                a, c = o.CPoint(i), o.CPoint((i + 1) % n)
                out.append((MM(a.x), MM(a.y), MM(c.x), MM(c.y)))
        return out
    if t in (pcbnew.SHAPE_T_ARC, pcbnew.SHAPE_T_CIRCLE):
        if t == pcbnew.SHAPE_T_CIRCLE:
            cx, cy, r = MM(s.GetCenter().x), MM(s.GetCenter().y), MM(s.GetRadius())
            a0, sweep = 0.0, 2 * math.pi
        else:
            cx, cy, r = MM(s.GetCenter().x), MM(s.GetCenter().y), MM(s.GetRadius())
            st = s.GetStart()
            a0 = math.atan2(MM(st.y) - cy, MM(st.x) - cx)
            sweep = math.radians(s.GetArcAngle().AsDegrees())
        n = max(4, int(abs(sweep) * r / 0.3))
        pts = [(cx + r * math.cos(a0 + sweep * i / n), cy + r * math.sin(a0 + sweep * i / n)) for i in range(n + 1)]
        return [(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(n)]
    return []


for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        edges += shape_segs(d)
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.Edge_Cuts and g.GetClass() == "PCB_SHAPE":
            edges += shape_segs(g)
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)


def seg_seg_dist(a, c):
    """Distance between two segments (x1, y1, x2, y2)."""

    def pd(px, py, s):
        x1, y1, x2, y2 = s
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
        return math.hypot(px - x1 - t * dx, py - y1 - t * dy)

    def cross(s, q):
        (x1, y1, x2, y2), (x3, y3, x4, y4) = s, q
        d1 = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
        d2 = (x2 - x1) * (y4 - y1) - (y2 - y1) * (x4 - x1)
        d3 = (x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)
        d4 = (x4 - x3) * (y2 - y3) - (y4 - y3) * (x2 - x3)
        return d1 * d2 < 0 and d3 * d4 < 0

    if cross(a, c):
        return 0.0
    return min(pd(a[0], a[1], c), pd(a[2], a[3], c), pd(c[0], c[1], a), pd(c[2], c[3], a))


def on_board(x, y, clr):
    p = pcbnew.VECTOR2I(mm(x), mm(y))
    if not outline.Contains(p):
        return False
    return all(
        seg_seg_dist((x, y, x, y), e) >= clr for e in edges if abs(e[0] - x) < 10 + clr or abs(e[2] - x) < 10 + clr
    )


def hits_pad(seg, clr, skip=None):
    x1, y1, x2, y2 = seg
    s = pcbnew.SEG(pcbnew.VECTOR2I(mm(x1), mm(y1)), pcbnew.VECTOR2I(mm(x2), mm(y2)))
    lo_x, hi_x, lo_y, hi_y = min(x1, x2) - clr - 1, max(x1, x2) + clr + 1, min(y1, y2) - clr - 1, max(y1, y2) + clr + 1
    for _p, sh, bb in pad_shapes:
        if MM(bb.GetRight()) < lo_x or MM(bb.GetLeft()) > hi_x or MM(bb.GetBottom()) < lo_y or MM(bb.GetTop()) > hi_y:
            continue
        if sh.Collide(s, mm(clr)):
            return True
    return False


# --- 1. clip the outlines -----------------------------------------------------------------------------------------
def fp_area(fp):
    bb = (
        fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount()
        else fp.GetBoundingBox(False)
    )
    return MM(bb.GetWidth()) * MM(bb.GetHeight())


graphics = []  # (fp, item, segs, width)
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetLayer() == F and g.GetClass() == "PCB_SHAPE":
            graphics.append((fp, g, shape_segs(g), MM(g.GetWidth())))
areas = {fp.GetReference(): fp_area(fp) for fp in b.GetFootprints()}
STEP = 0.1


def pieces(segs):
    out = []
    for x1, y1, x2, y2 in segs:
        L = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(math.ceil(L / STEP)))
        for i in range(n):
            out.append(
                (
                    x1 + (x2 - x1) * i / n,
                    y1 + (y2 - y1) * i / n,
                    x1 + (x2 - x1) * (i + 1) / n,
                    y1 + (y2 - y1) * (i + 1) / n,
                )
            )
    return out


all_pieces = [(fp.GetReference(), w, p) for fp, g, segs, w in graphics for p in pieces(segs)]
ALL = {}
for r2, w2, p2 in all_pieces:
    ALL.setdefault((int(p2[0]), int(p2[1])), []).append((r2, w2, p2))


def near_smaller(ref, w, pc):
    for gx in range(int(pc[0]) - 1, int(pc[0]) + 2):
        for gy in range(int(pc[1]) - 1, int(pc[1]) + 2):
            for r2, w2, p2 in ALL.get((gx, gy), []):
                if r2 == ref or areas[r2] >= areas[ref]:
                    continue
                if seg_seg_dist(pc, p2) < (w + w2) / 2 + SILK_CLR:
                    return True
    return False


clipped = 0
kept_pieces = []
for fp, g, segs, w in graphics:
    keep = []
    for pc in pieces(segs):
        mx, my = (pc[0] + pc[2]) / 2, (pc[1] + pc[3]) / 2
        ok = (
            on_board(pc[0], pc[1], EDGE_CLR + w / 2)
            and on_board(pc[2], pc[3], EDGE_CLR + w / 2)
            and not hits_pad(pc, PAD_CLR + w / 2)
            and not near_smaller(fp.GetReference(), w, pc)
        )
        keep.append((pc, ok))
    if all(ok for pc, ok in keep):
        kept_pieces += [(fp.GetReference(), w, pc) for pc, ok in keep]
        continue
    # rewrite the item as the runs of pieces that are kept
    clipped += 1
    fp.Remove(g)
    run = []

    def flush(run, fp=fp, w=w):
        if run:
            s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(pcbnew.VECTOR2I(mm(run[0][0]), mm(run[0][1])))
            s.SetEnd(pcbnew.VECTOR2I(mm(run[-1][2]), mm(run[-1][3])))
            s.SetWidth(mm(w))
            s.SetLayer(F)
            fp.Add(s)

    prev = None
    for pc, ok in keep:
        if ok:
            kept_pieces.append((fp.GetReference(), w, pc))
            # a run continues while the pieces are joined and in line
            if run and (
                abs(run[-1][2] - pc[0]) > 1e-6
                or abs(run[-1][3] - pc[1]) > 1e-6
                or abs((run[0][2] - run[0][0]) * (pc[3] - pc[1]) - (run[0][3] - run[0][1]) * (pc[2] - pc[0])) > 1e-6
            ):
                flush(run)
                run = []
            run.append(pc)
        else:
            flush(run)
            run = []
    flush(run)
print("outlines clipped:", clipped)

# a grid of the kept outline pieces, for the text checks
GRID = {}
for _ref, w, pc in kept_pieces:
    for gx in range(int(min(pc[0], pc[2])), int(max(pc[0], pc[2])) + 1):
        for gy in range(int(min(pc[1], pc[3])), int(max(pc[1], pc[3])) + 1):
            GRID.setdefault((gx, gy), []).append((w, pc))

# --- 2. the text --------------------------------------------------------------------------------------------------
COMBINED = "${REFERENCE} ${VALUE}"
# text that stays where it is (the power supply's markings; not a connector's label from an earlier run)
fixed_rects = []
for fp in b.GetFootprints():
    for g in fp.GraphicalItems():
        if g.GetClass() == "PCB_TEXT" and g.GetLayer() == F and g.IsVisible() and g.GetText() != COMBINED:
            bb = g.GetBoundingBox()
            fixed_rects.append((MM(bb.GetLeft()), MM(bb.GetTop()), MM(bb.GetRight()), MM(bb.GetBottom())))

for d in b.GetDrawings():  # board-level silk: the logo, pin_labels.py's text
    if d.GetLayer() == F:
        bb = d.GetEffectiveTextShape().BBox() if d.GetClass() == "PCB_TEXT" else d.GetBoundingBox()
        fixed_rects.append((MM(bb.GetLeft()), MM(bb.GetTop()), MM(bb.GetRight()), MM(bb.GetBottom())))
for g in list(b.Groups()):  # the arrows of an earlier run
    if g.GetName() == "silk arrows":
        for it in list(g.GetItems()):
            b.Delete(it)
        b.Delete(g)


def overlaps(r, q):
    return not (r[2] + SILK_CLR < q[0] or q[2] + SILK_CLR < r[0] or r[3] + SILK_CLR < q[1] or q[3] + SILK_CLR < r[1])


def static_ok(r):
    """Clear of the board's edges, pads, outlines and the fixed text: checked once per candidate."""
    x0, y0, x1, y1 = r
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, (y0 + y1) / 2)):
        if not on_board(x, y, EDGE_CLR):
            return False
    sides = [
        (x0, y0, x1, y0),
        (x1, y0, x1, y1),
        (x1, y1, x0, y1),
        (x0, y1, x0, y0),
        (x0, (y0 + y1) / 2, x1, (y0 + y1) / 2),
    ]
    for s in sides:
        if hits_pad(s, PAD_CLR):
            return False
    if any(overlaps(r, q) for q in fixed_rects):
        return False
    if any(not (r[2] < s[0] or s[2] < r[0] or r[3] < s[1] or s[3] < r[1]) for s in SHADOWS.values()):
        return False
    for gx in range(int(x0 - 1), int(x1) + 2):
        for gy in range(int(y0 - 1), int(y1) + 2):
            for w, pc in GRID.get((gx, gy), []):
                # a piece inside the rectangle, or within clearance of its sides
                if (
                    x0 - w / 2 - SILK_CLR < (pc[0] + pc[2]) / 2 < x1 + w / 2 + SILK_CLR
                    and y0 - w / 2 - SILK_CLR < (pc[1] + pc[3]) / 2 < y1 + w / 2 + SILK_CLR
                ):
                    return False
    return True


texts = []  # (fp, field, kind): kind 'ref', or 'label' for a connector's reference and name in one text
for fp in b.GetFootprints():
    if fp.GetReference().startswith(LABELLED):
        # one label, "J5 Stop", instead of the reference and the value apart
        old = [g for g in fp.GraphicalItems() if g.GetClass() == "PCB_TEXT" and g.GetText() == COMBINED]
        for g in old:
            fp.Remove(g)
        lab = pcbnew.PCB_TEXT(fp)
        lab.SetText(COMBINED)
        lab.SetLayer(F)
        fp.Add(lab)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        texts.append((fp, lab, "label"))
    else:
        texts.append((fp, fp.Reference(), "ref"))

_ext = {}


def extent(field, size, thick):
    """The text's width and height at this size, unrotated (mm)."""
    k = (field.GetShownText(False), size)
    if k not in _ext:
        field.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        field.SetTextThickness(mm(thick))
        field.SetTextAngleDegrees(0)
        # the strokes themselves (the text box includes line spacing), and their thickness
        bb = field.GetEffectiveTextShape().BBox()
        _ext[k] = (MM(bb.GetWidth()) + thick, MM(bb.GetHeight()) + thick)
    return _ext[k]


def under(fp):
    """The shadow of another part that this one is under, if any."""
    p = fp.GetPosition()
    x, y = MM(p.x), MM(p.y)
    for k, s in SHADOWS.items():
        if k != fp.GetReference() and not k.startswith("pipe") and s[0] < x < s[2] and s[1] < y < s[3]:
            return s
    return None


def arrow_ok(a):
    """An arrow's shaft: on the board, clear of pads, outlines and the fixed text."""
    x1, y1, x2, y2 = a
    if hits_pad(a, PAD_CLR + ARROW_W / 2) or not on_board(x1, y1, EDGE_CLR) or not on_board(x2, y2, EDGE_CLR):
        return False
    r = (min(x1, x2) - ARROW_W, min(y1, y2) - ARROW_W, max(x1, x2) + ARROW_W, max(y1, y2) + ARROW_W)
    if any(overlaps(r, q) for q in fixed_rects):
        return False
    for gx in range(int(r[0] - 1), int(r[2]) + 2):
        for gy in range(int(r[1] - 1), int(r[3]) + 2):
            for w, pc in GRID.get((gx, gy), []):
                if seg_seg_dist(a, pc) < (w + ARROW_W) / 2 + SILK_CLR:
                    return False
    return True


def candidates(fp, field, kind, ref_rect=None):
    ref = fp.GetReference()
    if ref in SHADOWS:
        X0, Y0, X1, Y1 = SHADOWS[ref]
    else:
        bb = (
            fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
            if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount()
            else fp.GetBoundingBox(False)
        )
        X0, Y0, X1, Y1 = MM(bb.GetLeft()), MM(bb.GetTop()), MM(bb.GetRight()), MM(bb.GetBottom())
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    big = (X1 - X0) > 8 and (Y1 - Y0) > 8 and ref not in SHADOWS
    out = []
    sh = under(fp) if kind == "ref" else None
    if sh:
        # beside the module it's under, with an arrow from the label to the module's edge, pointing at the part
        px, py = cx, cy
        for si, (size, thick) in enumerate(SIZES):
            w0, h0 = extent(field, size, thick)
            for side in ("left", "right", "top", "bottom"):
                for L in (1.2, 1.8, 2.5, 3.5) if side in ("left", "right") else (1.4, 1.8, 2.5, 3.5):
                    # the arrow near the part, not just anywhere along the edge
                    for slide in (0, -1, 1, -2, 2, -3, 3, -4, 4, -5, 5):
                        if side in ("left", "right"):
                            ex = sh[0] - 0.4 if side == "left" else sh[2] + 0.4
                            ey = min(max(py + slide, sh[1] + 1), sh[3] - 1)
                            sx = ex - L if side == "left" else ex + L
                            x = sx - w0 / 2 - 0.2 if side == "left" else sx + w0 / 2 + 0.2
                            y = ey
                        else:
                            ey = sh[1] - 0.4 if side == "top" else sh[3] + 0.4
                            ex = min(max(px + slide, sh[0] + 1), sh[2] - 1)
                            sy = ey - L if side == "top" else ey + L
                            x, y = ex, (sy - h0 / 2 - 0.2 if side == "top" else sy + h0 / 2 + 0.2)
                            sx = ex
                        a = (sx, y if side in ("left", "right") else sy, ex, ey)
                        r = (x - w0 / 2, y - h0 / 2, x + w0 / 2, y + h0 / 2)
                        score = math.hypot(ex - px, ey - py) + L + 1.5 * si
                        out.append((score, x, y, 0, size, thick, r, a))
                        if side in ("top", "bottom"):
                            # or the label beside a short upright arrow, where there's little room above or below
                            for s_ in (1, -1):
                                y2 = (ey + sy) / 2
                                x2 = ex + s_ * (0.35 + w0 / 2)
                                r2 = (x2 - w0 / 2, y2 - h0 / 2, x2 + w0 / 2, y2 + h0 / 2)
                                out.append((score + 0.3, x2, y2, 0, size, thick, r2, a))
        out.sort(key=lambda c: c[0])
        return out
    for si, (size, thick) in enumerate(SIZES):
        w0, h0 = extent(field, size, thick)
        for rot in (90,) if kind == "label" and ref in SIDEWAYS else (0, 90):
            w, h = (w0, h0) if rot == 0 else (h0, w0)
            pts = []
            for d in (-0.7, -0.4, -0.1, 0.1, 0.4, 0.8, 1.3, 2.0, 3.0):  # inside the courtyard, if the pads allow
                for f in (0.5, 0.25, 0.75, 0.0, 1.0, -0.3, 1.3, -0.6, 1.6):
                    pts.append((X0 + f * (X1 - X0), Y0 - d - h / 2))
                    pts.append((X0 + f * (X1 - X0), Y1 + d + h / 2))
                    pts.append((X0 - d - w / 2, Y0 + f * (Y1 - Y0)))
                    pts.append((X1 + d + w / 2, Y0 + f * (Y1 - Y0)))
            if big:
                for fx in [i / 6 for i in range(1, 6)]:
                    for fy in [i / 6 for i in range(1, 6)]:
                        pts.append((X0 + fx * (X1 - X0), Y0 + fy * (Y1 - Y0)))
            for x, y in pts:
                r = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                score = math.hypot(x - cx, y - cy) + 1.5 * si + (0.6 if rot else 0)
                if PREFER.get(ref) == "+y" and y > cy:  # (the board's Y is the box's -Y)
                    continue
                out.append((score, x, y, rot, size, thick, r, None))
    out.sort(key=lambda c: c[0])
    return out


# Where each part is, for telling which part a label is nearest (its pads' box; a module's shadow)
def part_box(fp):
    if fp.GetReference() in SHADOWS:
        return SHADOWS[fp.GetReference()]
    xs = [MM(p.GetBoundingBox().GetLeft()) for p in fp.Pads()] + [MM(p.GetBoundingBox().GetRight()) for p in fp.Pads()]
    ys = [MM(p.GetBoundingBox().GetTop()) for p in fp.Pads()] + [MM(p.GetBoundingBox().GetBottom()) for p in fp.Pads()]
    return (min(xs), min(ys), max(xs), max(ys))


BOXES = {fp.GetReference(): part_box(fp) for fp in b.GetFootprints() if len(fp.Pads())}


def box_dist(x, y, q):
    return math.hypot(max(q[0] - x, 0, x - q[2]), max(q[1] - y, 0, y - q[3]))


def unambiguous(ref, c):
    """A connector's label must be nearer its own connector than any other part."""
    if not ref.startswith(LABELLED):
        return True
    x, y = c[1], c[2]
    own = box_dist(x, y, BOXES[ref])
    return all(box_dist(x, y, q) > own + 0.15 for r2, q in BOXES.items() if r2 != ref and not r2.startswith("U1"))


placed = []
ref_rects = {}
todo = list(texts)
failed = []
static = {
    (t[0].GetReference(), t[2]): [
        c
        for c in candidates(*t)
        if unambiguous(t[0].GetReference(), c) and static_ok(c[6]) and (c[7] is None or arrow_ok(c[7]))
    ]
    for t in todo
}
arrows = pcbnew.PCB_GROUP(b)
arrows.SetName("silk arrows")
b.Add(arrows)


def arect(a):
    return (min(a[0], a[2]) - 0.6, min(a[1], a[3]) - 0.6, max(a[0], a[2]) + 0.6, max(a[1], a[3]) + 0.6)


def draw_arrow(a):
    x1, y1, x2, y2 = a
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    segs = [(x1, y1, x2, y2)]
    for s in (1, -1):  # the head, 30 degrees each side, 0.7 long
        c, sn = math.cos(math.radians(150 * s)), math.sin(math.radians(150 * s))
        segs.append((x2, y2, x2 + 0.7 * (ux * c - uy * sn), y2 + 0.7 * (ux * sn + uy * c)))
    for q in segs:
        sh = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        sh.SetStart(pcbnew.VECTOR2I(mm(q[0]), mm(q[1])))
        sh.SetEnd(pcbnew.VECTOR2I(mm(q[2]), mm(q[3])))
        sh.SetWidth(mm(ARROW_W))
        sh.SetLayer(F)
        b.Add(sh)
        arrows.AddItem(sh)


while todo:
    # the most hemmed-in first
    best = None
    refs_left = [t for t in todo if t[2] in ("ref", "label")]
    under_left = [t for t in refs_left if under(t[0]) or t[0].GetReference() in PREFER]
    for t in under_left or refs_left or todo:  # the parts under modules first, then the rest, then the names
        fp, field, kind = t
        cands = [
            c
            for c in static[(fp.GetReference(), kind)]
            if not any(overlaps(c[6], q) for q in placed)
            and (c[7] is None or not any(overlaps(arect(c[7]), q) for q in placed))
        ]
        if best is None or len(cands) < len(best[1]):
            best = (t, cands)
        if len(cands) <= 1:
            break
    (fp, field, kind), cands = best
    todo.remove((fp, field, kind))
    if not cands:
        failed.append(f"{fp.GetReference()} {kind}")
        if kind == "label":  # no room for the name: the reference alone, then
            fp.Remove(field)
            fp.Reference().SetVisible(True)
            t_ = (fp, fp.Reference(), "ref")
            static[(fp.GetReference(), "ref")] = [
                c
                for c in candidates(*t_)
                if unambiguous(fp.GetReference(), c) and static_ok(c[6]) and (c[7] is None or arrow_ok(c[7]))
            ]
            todo.append(t_)
        continue
    score, x, y, rot, size, thick, r, a = cands[0]
    if a:
        draw_arrow(a)
        placed.append(arect(a))
    field.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    field.SetTextThickness(mm(thick))
    field.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    field.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    field.SetKeepUpright(True)
    field.SetTextAngleDegrees(rot)
    field.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    field.SetLayer(F)
    field.SetVisible(True)
    placed.append(r)
    if kind == "ref":
        ref_rects[fp.GetReference()] = r
print("text placed:", len(placed), "not placed:", failed)
b.Save(sys.argv[2])
