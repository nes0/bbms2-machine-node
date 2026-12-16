"""Label the pins: the display loom's colours on the front by J4; every wire's signal, and the modules' pins, on
the back.

    python3 pin_labels.py IN.kicad_pcb OUT.kicad_pcb

Front: beside each of J4's pins, the colour of the wire in the loom that comes with the display (WeAct 2.13"),
abbreviated as IEC 60757 has them (RD, BK, YE, GN, BU, WH, OG, VT).

Back, mirrored to read from the back: beside each pin that a wire goes to, its signal (the display's by the names
on the module and its loom, SDA, SCL, RES, ..., so the three can be matched up; the buttons', the sounder's, and
the mains wires' pads); and beside each of the modules' pins (the ESP32, the RFID reader, the power supply, the
relay), its name.

A row of pins has its labels all on one side, in line, the same distance off: upright beside a row across the
board, flat beside one up it. Each goes as near its pin as it will fit, clear of pads, the board's edges, other
silk and (on the front) the modules' shadows; J4's colours take the place of its outline's edge. Not clear of the
references and connectors' names: run silk.py after this, and it places those round these labels. They're
board-level text in two groups, 'pin labels front' and 'pin labels back'; running it again replaces them.
"""

import math
import sys

import pcbnew

mm, MM = pcbnew.FromMM, pcbnew.ToMM
PAD_CLR = 0.15
EDGE_CLR = 0.3
SILK_CLR = 0.15
SIZES = [(1.0, 0.15), (0.8, 0.12)]

# The display's loom: J4's nets, and the colour of the wire and the module's name for each.
DISPLAY = {
    "+3V3": ("RD", "VCC"),
    "GND": ("BK", "GND"),
    "/EPD_MOSI": ("YE", "SDA"),
    "/EPD_SCK": ("GN", "SCL"),
    "/EPD_CS": ("BU", "CS"),
    "/EPD_DC": ("WH", "DC"),
    "/EPD_RST": ("OG", "RES"),
    "/EPD_BUSY": ("VT", "BUSY"),
}
# The other wires' pins, by net (short enough to stand between J4's pins and J5 to J7's: 3 mm).
NAMES = {"/STOP_EXT": "STOP", "/FAULT_EXT": "FLT", "/BUZZER_OUT": "SND", "GND": "GND"}
WIRED = ["J4", "J5", "J6", "J7"]  # pin by pin
SINGLE = ["J1", "J2", "J3", "J8"]  # one pad each: the connector's name (its value: L in, N out, ...)
# The modules' pins, on the back, by pad number. The ESP32's by GPIO number (as the firmware has them), with
# EN, VIN, GND and 3V3: short, as its left-hand row is 3 mm from the RFID reader's pins. The others by their
# symbols' pin names (the relay's symbol has none: its datasheet's).
MODULES = {
    "U1": {
        1: "EN",
        2: "36",
        3: "39",
        4: "34",
        5: "35",
        6: "32",
        7: "33",
        8: "25",
        9: "26",
        10: "27",
        11: "14",
        12: "12",
        13: "13",
        14: "GND",
        15: "VIN",
        16: "3V3",
        17: "GND",
        18: "15",
        19: "2",
        20: "4",
        21: "16",
        22: "17",
        23: "5",
        24: "18",
        25: "19",
        26: "21",
        27: "3",
        28: "1",
        29: "22",
        30: "23",
    },
    "U2": {1: "TX", 2: "RX", 3: "NC", 4: "GND", 5: "+5V", 6: "LED", 7: "+5V", 8: "GND"},
    "PS1": {1: "AC/L", 2: "AC/N", 3: "-Vout", 4: "+Vout"},
    "K1": {1: "COM", 2: "COIL", 3: "NO", 4: "NC", 5: "COIL"},
}


def rows(pads):
    """A part's pads in rows: those in line (the same X, or the same Y, to 0.05), each row with the angle for its
    labels: flat beside a row up the board, upright beside one across it. A pad in no row is a row on its own."""
    out, left = [], list(pads)
    while left:
        p = left.pop(0)
        P = p.GetPosition()
        same_x = [q for q in left if abs(q.GetPosition().x - P.x) < mm(0.05)]
        same_y = [q for q in left if abs(q.GetPosition().y - P.y) < mm(0.05)]
        if len(same_x) >= len(same_y) and same_x:
            row, ang = [p] + same_x, 0
        elif same_y:
            row, ang = [p] + same_y, 90
        else:
            row, ang = [p], 0
        for q in row[1:]:
            left.remove(q)
        out.append((sorted(row, key=lambda q: (q.GetPosition().x, q.GetPosition().y)), ang))
    return out


# What covers the front with the modules fitted (box coordinates, as in silk.py): no label under these.
SHADOWS_BOX = [
    (-56.0, -17.9, -27.5, 35.3),
    (-23.8, -9.9, 27.2, 13.9),
    (-10.6, -27.2, 8.6, -11.6),
    (0.3, 20.5, 18.5, 30.7),
    (13.8, -13.8, 23.8, -10.8),
]
SHADOWS = [(100 + r[0], 100 - r[3], 100 + r[2], 100 - r[1]) for r in SHADOWS_BOX]

b = pcbnew.LoadBoard(sys.argv[1])
for g in list(b.Groups()):
    if g.GetName() in ("pin labels front", "pin labels back"):
        for it in list(g.GetItems()):
            b.Delete(it)
        b.Delete(g)

outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)


def edge_ok(r):
    x0, y0, x1, y1 = r
    pts = [(x0 + (x1 - x0) * i / 4, y) for i in range(5) for y in (y0, y1)] + [
        (x, y0 + (y1 - y0) * i / 2) for i in range(3) for x in (x0, x1)
    ]
    if not all(outline.Contains(pcbnew.VECTOR2I(mm(px), mm(py))) for px, py in pts):
        return False
    # and EDGE_CLR from every edge
    q = (x0 - EDGE_CLR, y0 - EDGE_CLR, x1 + EDGE_CLR, y1 + EDGE_CLR)
    pts = [(q[0] + (q[2] - q[0]) * i / 6, y) for i in range(7) for y in (q[1], q[3])] + [
        (x, q[1] + (q[3] - q[1]) * i / 3) for i in range(4) for x in (q[0], q[2])
    ]
    return all(outline.Contains(pcbnew.VECTOR2I(mm(px), mm(py))) for px, py in pts)


def rect_of(bb, grow=0.0):
    return (MM(bb.GetLeft()) - grow, MM(bb.GetTop()) - grow, MM(bb.GetRight()) + grow, MM(bb.GetBottom()) + grow)


def overlaps(r, q, clr):
    return not (r[2] + clr <= q[0] or q[2] + clr <= r[0] or r[3] + clr <= q[1] or q[3] + clr <= r[1])


def seg_rect_dist(s, r):
    """Distance from a segment to a rectangle (0 if it crosses it)."""
    x1, y1, x2, y2 = s
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.05))
    d = 1e9
    for i in range(n + 1):
        px, py = x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n
        d = min(d, math.hypot(max(r[0] - px, 0, px - r[2]), max(r[1] - py, 0, py - r[3])))
    return d


def obstacles(layer_cu, layer_silk):
    pads = [rect_of(p.GetBoundingBox()) for p in b.GetPads() if p.IsOnLayer(layer_cu)]
    texts, segs = [], []
    for fp in b.GetFootprints():
        # (not the references and connectors' names: silk.py places those, after, round these labels)
        for t in [
            g for g in fp.GraphicalItems() if g.GetClass() == "PCB_TEXT" and g.GetText() != "${REFERENCE} ${VALUE}"
        ]:
            if t.GetLayer() == layer_silk and t.IsVisible():
                texts.append(rect_of(t.GetEffectiveTextShape().BBox()))
        for g in fp.GraphicalItems():
            if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == layer_silk:
                if g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                    segs.append(
                        (
                            MM(g.GetStart().x),
                            MM(g.GetStart().y),
                            MM(g.GetEnd().x),
                            MM(g.GetEnd().y),
                            MM(g.GetWidth()),
                            fp.GetReference(),
                            g,
                        )
                    )
                else:
                    texts.append(rect_of(g.GetBoundingBox()))
    arrows = set()  # silk.py's arrows from an earlier run: it draws them again, after, round these labels
    for g in b.Groups():
        if g.GetName() == "silk arrows":
            arrows |= {it.m_Uuid.AsString() for it in g.GetItems()}
    for d in b.GetDrawings():
        if d.GetLayer() != layer_silk or d.m_Uuid.AsString() in arrows:
            continue
        if d.GetClass() == "PCB_TEXT":
            texts.append(rect_of(d.GetEffectiveTextShape().BBox()))
        elif d.GetClass() == "PCB_SHAPE" and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            segs.append(
                (MM(d.GetStart().x), MM(d.GetStart().y), MM(d.GetEnd().x), MM(d.GetEnd().y), MM(d.GetWidth()), None, d)
            )
        else:
            texts.append(rect_of(d.GetBoundingBox()))
    return pads, texts, segs


def make_text(s, ang, layer_silk, mirrored, size, thick):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(layer_silk)
    t.SetMirrored(mirrored)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(thick))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(ang)
    t.SetKeepUpright(False)
    t.SetPosition(pcbnew.VECTOR2I(0, 0))
    e = rect_of(t.GetEffectiveTextShape().BBox())
    return t, e[2] - e[0] + thick, e[3] - e[1] + thick


def place(groups, layer_cu, layer_silk, mirrored, shadows, group_name, sizes=SIZES, over_outline=False):
    """groups: lists of (pad, text, angle), a connector's pins. A connector's labels all go on the same side of its
    pins, in line with them and the same distance off, the nearest side that they all fit; failing that, each
    pin's on its own nearest side. over_outline: the labels may go over the connector's own outline, which then
    gives way to them."""
    pads, texts, segs = obstacles(layer_cu, layer_silk)
    group = pcbnew.PCB_GROUP(b)
    group.SetName(group_name)
    b.Add(group)
    own = [None]

    def ok(r):
        if not edge_ok(r) or any(overlaps(r, q, PAD_CLR) for q in pads):
            return False
        if any(overlaps(r, q, SILK_CLR) for q in texts) or any(overlaps(r, q, 0) for q in shadows):
            return False
        return not any(
            seg_rect_dist(sg[:4], r) < sg[4] / 2 + SILK_CLR
            for sg in segs
            if not (over_outline and sg[5] == own[0])
            and overlaps(r, (min(sg[0], sg[2]), min(sg[1], sg[3]), max(sg[0], sg[2]), max(sg[1], sg[3])), 1)
        )

    def spot(pad, w, h, d, dx, dy):
        P = pad.GetPosition()
        px, py = MM(P.x), MM(P.y)
        pr = rect_of(pad.GetBoundingBox())
        cx = px + dx * ((pr[2] - pr[0]) / 2 + PAD_CLR + d + w / 2)
        cy = py + dy * ((pr[3] - pr[1]) / 2 + PAD_CLR + d + h / 2)
        return cx, cy, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    def search(items):
        """The best (score, [(text, cx, cy, rect)]) with every label of items placed on one side, or None."""
        best = None
        for si, (size, thick) in enumerate(sizes):
            made = [make_text(s, ang, layer_silk, mirrored, size, thick) for pad, s, ang in items]
            for di, (dx, dy) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
                for d in [0.0, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5]:
                    spots = [spot(pad, w, h, d, dx, dy) for (pad, s, ang), (t, w, h) in zip(items, made, strict=False)]
                    rs = [sp[2] for sp in spots]
                    if all(ok(r) for r in rs) and not any(
                        overlaps(rs[i], rs[j], SILK_CLR) for i in range(len(rs)) for j in range(i)
                    ):
                        score = d + 1.0 * si + 0.05 * di
                        if best is None or score < best[0]:
                            best = (
                                score,
                                [(t, cx, cy, r) for (t, w, h), (cx, cy, r) in zip(made, spots, strict=False)],
                            )
                        break
        return best

    failed = []
    for items in groups:
        own[0] = items[0][0].GetParentFootprint().GetReference()
        found = search(items)
        chosen = found[1] if found else []
        if not found:  # each on its own
            for it in items:
                one = search([it])
                if one:
                    chosen += one[1]
                    texts.append(one[1][0][3])
                else:
                    failed.append(it[1])
        for t, cx, cy, r in chosen:
            t.SetPosition(pcbnew.VECTOR2I(mm(cx), mm(cy)))
            b.Add(t)
            group.AddItem(t)
            texts.append(r)
        if over_outline:  # the outline's lines that the labels now cover go
            for sg in [sg for sg in segs if sg[5] == own[0]]:
                if any(seg_rect_dist(sg[:4], r) < sg[4] / 2 + SILK_CLR for t, cx, cy, r in chosen):
                    sg[6].GetParentFootprint().Remove(sg[6])
                    segs.remove(sg)
    return failed


fps = {f.GetReference(): f for f in b.GetFootprints()}
front, back = [], []
for ref in WIRED:
    pins = sorted(fps[ref].Pads(), key=lambda p: int(p.GetNumber()))
    if ref == "J4":
        front.append([(p, DISPLAY[p.GetNetname()][0], 0) for p in pins])
        back.append([(p, DISPLAY[p.GetNetname()][1], 90) for p in pins])
    else:
        back.append([(p, NAMES[p.GetNetname()], 90) for p in pins])
for ref, names in MODULES.items():
    for row, ang in rows([p for p in fps[ref].Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]):
        back.append([(p, names[int(p.GetNumber())], ang) for p in row])
for ref in SINGLE:
    back.append([(list(fps[ref].Pads())[0], fps[ref].GetValue(), 90)])

# the colours small and tight to the pins, in place of the header's outline (the row of them marks its edge), to
# leave room beyond them for the connector's name and the labels of the parts under the ESP32
f1 = place(front, pcbnew.F_Cu, pcbnew.F_SilkS, False, SHADOWS, "pin labels front", SIZES[-1:], over_outline=True)
f2 = place(back, pcbnew.B_Cu, pcbnew.B_SilkS, True, [], "pin labels back")
print("front:", sum(map(len, front)) - len(f1), "placed", ("; not placed: " + ", ".join(f1)) if f1 else "")
print("back:", sum(map(len, back)) - len(f2), "placed", ("; not placed: " + ", ".join(f2)) if f2 else "")
b.Save(sys.argv[2])
