"""Draw the assembly and installation guides' figures, as SVG, into img/.

    python3 hardware/assembly/figures.py

The board figures are drawn from the KiCad board (../kicad/machine-node.kicad_pcb) through KiCad's own Python
module, pcbnew, so run it with the Python that KiCad installed (on Linux, the system python3). The rest are line
drawings, to explain rather than to scale. One style throughout: black lines, grey for what's there but not the
point, and one highlight colour for what the step is about.
"""

import math
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
BOARD = os.path.join(HERE, "..", "kicad", "machine-node.kicad_pcb")

INK = "#1d1d1d"
GREY = "#a0a0a0"
GREY_FILL = "#efefef"
ACC = "#d9480f"  # the highlight
ACC_FILL = "#fde3d4"  # the same, pale
WHITE = "#ffffff"
FONT = "Helvetica, Arial, Liberation Sans, DejaVu Sans, sans-serif"


# ---- Drawing --------------------------------------------------------------------------------------------------


def _dash(dash):
    return f' stroke-dasharray="{dash}"' if dash else ""


def _pts(points):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in points)


class Svg:
    def __init__(self, w, h, dx=0):
        """dx: room added on the left; everything drawn is moved right by it."""
        self.w, self.h, self.dx, self.parts = w + dx, h, dx, []

    def raw(self, s):
        self.parts.append(s)

    def line(self, x1, y1, x2, y2, c=INK, w=1.5, dash=None):
        self.raw(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" '
            f'stroke-linecap="round"{_dash(dash)}/>'
        )

    def poly(self, points, c=INK, w=1.5, fill="none", closed=False, dash=None):
        tag = "polygon" if closed else "polyline"
        self.raw(
            f'<{tag} points="{_pts(points)}" stroke="{c}" stroke-width="{w}" fill="{fill}" '
            f'stroke-linejoin="round" stroke-linecap="round"{_dash(dash)}/>'
        )

    def rect(self, x, y, w, h, c=INK, sw=1.5, fill="none", r=0, dash=None):
        self.raw(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" stroke="{c}" '
            f'stroke-width="{sw}" fill="{fill}"{_dash(dash)}/>'
        )

    def circle(self, cx, cy, r, c=INK, sw=1.5, fill="none", dash=None):
        self.raw(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" stroke="{c}" stroke-width="{sw}" '
            f'fill="{fill}"{_dash(dash)}/>'
        )

    def path(self, d, c=INK, sw=1.5, fill="none", dash=None):
        self.raw(
            f'<path d="{d}" stroke="{c}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" '
            f'stroke-linecap="round"{_dash(dash)}/>'
        )

    def text(self, x, y, s, size=13, c=INK, anchor="start", weight="normal", italic=False, rotate=0):
        style = ' font-style="italic"' if italic else ""
        rot = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate else ""
        lines = s.split("\n")
        spans = "".join(
            f'<tspan x="{x:.2f}" dy="{0 if i == 0 else 1.25 * size:.2f}">{escape(t)}</tspan>'
            for i, t in enumerate(lines)
        )
        self.raw(
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" fill="{c}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{style}{rot}>{spans}</text>'
        )

    def arrow(self, x1, y1, x2, y2, c=ACC, w=2.2, head=9, dash=None):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * 0.8 * math.cos(a), y2 - head * 0.8 * math.sin(a)
        self.line(x1, y1, bx, by, c, w, dash)
        left = (x2 - head * math.cos(a - 0.4), y2 - head * math.sin(a - 0.4))
        right = (x2 - head * math.cos(a + 0.4), y2 - head * math.sin(a + 0.4))
        self.poly([(x2, y2), left, right], c, 1, fill=c, closed=True)

    def curved_arrow(self, cx, cy, r, a0, a1, c=ACC, w=2.2, head=9):
        """An arc round (cx, cy) from angle a0 to a1 (degrees, clockwise on the page), with a head at a1."""
        n = 24
        pts = [
            (cx + r * math.cos(a), cy + r * math.sin(a))
            for a in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))
        ]  # fmt: skip
        self.poly(pts[:-2], c, w)
        self.arrow(*pts[-3], *pts[-1], c=c, w=w, head=head)

    def dim(self, x1, y1, x2, y2, label, c=INK, off=12, size=12):
        """A dimension: a line with an arrowhead at each end, and its label beside it (off: which side, how far)."""
        self.arrow(x1 + (x2 - x1) * 0.5, y1 + (y2 - y1) * 0.5, x1, y1, c, 1.1, 7)
        self.arrow(x1 + (x2 - x1) * 0.5, y1 + (y2 - y1) * 0.5, x2, y2, c, 1.1, 7)
        a = math.atan2(y2 - y1, x2 - x1)
        mx, my = (x1 + x2) / 2 - off * math.sin(a), (y1 + y2) / 2 + off * math.cos(a)
        vertical = abs(math.cos(a)) < 0.3
        if vertical:
            self.text(mx, my + size * 0.35, label, size, c, "end" if off > 0 else "start")
        else:
            self.text(mx, my + size * 0.35, label, size, c, "middle")

    def leader(self, px, py, tx, ty, label, c=INK, size=13, anchor=None, dot=True):
        """A label at (tx, ty) with a line to the point (px, py) it names."""
        if dot:
            self.circle(px, py, 2.6, c, 1, fill=c)
        self.line(px, py, tx, ty, c, 1.1)
        if anchor is None:
            anchor = "start" if tx >= px else "end"
        gap = 4 if anchor == "start" else -4
        self.text(tx + gap, ty + size * 0.35, label, size, c if c != GREY else INK, anchor)

    def badge(self, x, y, n, c=ACC, r=11):
        self.circle(x, y, r, c, 1, fill=c)
        self.text(x, y + 4.6, str(n), 13, WHITE, "middle", "bold")

    def tick(self, x, y, ok=True, size=16):
        if ok:
            self.poly(
                [(x - size * 0.5, y), (x - size * 0.15, y + size * 0.4), (x + size * 0.55, y - size * 0.45)], ACC, 3.2
            )
        else:
            self.line(x - size * 0.4, y - size * 0.4, x + size * 0.4, y + size * 0.4, INK, 3)
            self.line(x - size * 0.4, y + size * 0.4, x + size * 0.4, y - size * 0.4, INK, 3)

    def save(self, name):
        os.makedirs(IMG, exist_ok=True)
        body = "\n".join(self.parts)
        if self.dx:
            body = f'<g transform="translate({self.dx} 0)">\n{body}\n</g>'
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'<rect width="{self.w}" height="{self.h}" fill="{WHITE}"/>\n{body}\n</svg>\n'
        )
        with open(os.path.join(IMG, name + ".svg"), "w") as f:
            f.write(svg)
        print("img/" + name + ".svg")


# ---- The board, from KiCad --------------------------------------------------------------------------------------


class Board:
    """The board seen from above, front edge at the bottom: KiCad's own view of it, as the box's top view."""

    S = 6.4  # px per mm
    ML, MR, MT, MB = 250, 250, 44, 74

    def __init__(self):
        import pcbnew

        self.p = pcbnew
        self.b = pcbnew.LoadBoard(BOARD)
        bb = self.b.GetBoardEdgesBoundingBox()
        mm = pcbnew.ToMM
        self.x0, self.y0 = mm(bb.GetX()), mm(bb.GetY())
        self.bw, self.bh = mm(bb.GetWidth()), mm(bb.GetHeight())
        self.fp = {f.GetReference(): f for f in self.b.GetFootprints()}

    def xy(self, v):
        mm = self.p.ToMM
        return self.ML + (mm(v.x) - self.x0) * self.S, self.MT + (mm(v.y) - self.y0) * self.S

    def at(self, x_mm, y_mm):
        return self.ML + (x_mm - self.x0) * self.S, self.MT + (y_mm - self.y0) * self.S

    def centre(self, ref):
        """The middle of the footprint's outline (its origin is often pin 1)."""
        x0, y0, x1, y1 = self.bbox(ref)
        return (x0 + x1) / 2, (y0 + y1) / 2

    def bbox(self, ref):
        """The footprint's outline on the fabrication layer (or its courtyard), as page coordinates."""
        p = self.p
        f = self.fp[ref]
        xs, ys = [], []
        for layer in (p.F_Fab, p.F_CrtYd):
            for g in f.GraphicalItems():
                if isinstance(g, p.PCB_SHAPE) and g.GetLayer() == layer:
                    for line in self.shape_lines(g):
                        for x, y in line:
                            xs.append(x)
                            ys.append(y)
            if xs:
                break
        return min(xs), min(ys), max(xs), max(ys)

    def point(self, what):
        """A footprint's middle ("U2"), one of its pads ("U2:3"), or the middle of its cut-out ("U2:cutout")."""
        p = self.p
        if ":" not in what:
            return self.centre(what)
        ref, sub = what.split(":")
        f = self.fp[ref]
        if sub == "cutout":
            pts = [pt for g in f.GraphicalItems() if isinstance(g, p.PCB_SHAPE) and g.GetLayer() == p.Edge_Cuts
                   for line in self.shape_lines(g) for pt in line]  # fmt: skip
            return (min(x for x, _ in pts) + max(x for x, _ in pts)) / 2, (
                min(y for _, y in pts) + max(y for _, y in pts)
            ) / 2
        return self.xy(f.FindPadByNumber(sub).GetPosition())

    def shape_lines(self, s):
        """A shape as polylines, in page coordinates."""
        p = self.p
        t = s.GetShape()
        if t == p.SHAPE_T_SEGMENT:
            return [[self.xy(s.GetStart()), self.xy(s.GetEnd())]]
        if t == p.SHAPE_T_RECTANGLE:
            c = [self.xy(v) for v in s.GetRectCorners()]
            return [c + [c[0]]]
        if t == p.SHAPE_T_CIRCLE:
            cx, cy = self.xy(s.GetCenter())
            r = p.ToMM(s.GetRadius()) * self.S
            return [[(cx + r * math.cos(a * math.pi / 18), cy + r * math.sin(a * math.pi / 18)) for a in range(37)]]
        if t == p.SHAPE_T_ARC:
            cx, cy = self.xy(s.GetCenter())
            pts = [self.xy(s.GetStart()), self.xy(s.GetArcMid()), self.xy(s.GetEnd())]
            r = math.dist((cx, cy), pts[0])
            a0, am, a1 = (math.atan2(y - cy, x - cx) for x, y in pts)
            sweep = (a1 - a0) % (2 * math.pi)
            if (am - a0) % (2 * math.pi) > sweep:  # the mid point isn't on the way round anticlockwise: go back
                sweep -= 2 * math.pi
            return [
                [(cx + r * math.cos(a0 + sweep * i / 16), cy + r * math.sin(a0 + sweep * i / 16)) for i in range(17)]
            ]
        if t == p.SHAPE_T_POLY:
            ps = s.GetPolyShape()
            out = []
            for i in range(ps.OutlineCount()):
                o = ps.Outline(i)
                pts = [self.xy(o.CPoint(j)) for j in range(o.PointCount())]
                out.append(pts + pts[:1])
            return out
        return []

    def draw(self, svg, highlight=(), dim=(), hide=()):
        """The outline, every footprint's body in grey, and the highlighted footprints in the highlight colour.
        dim: footprints drawn fainter still (the small SMD parts, say); hide: not drawn."""
        p = self.p
        # the board itself
        x, y = self.at(self.x0, self.y0)
        svg.rect(x, y, self.bw * self.S, self.bh * self.S, "none", 0, fill="#fbfbf8")
        edges = [d for d in self.b.GetDrawings() if d.GetLayer() == p.Edge_Cuts and isinstance(d, p.PCB_SHAPE)]
        for f in self.fp.values():
            edges += [g for g in f.GraphicalItems() if isinstance(g, p.PCB_SHAPE) and g.GetLayer() == p.Edge_Cuts]
        # highlighted parts' fill first, under everything
        for ref in highlight:
            if ref in ("U1",):  # the sockets' outline is the whole ESP32 board, over the RFID reader: no fill
                continue
            x0, y0, x1, y1 = self.bbox(ref)
            svg.rect(x0, y0, x1 - x0, y1 - y0, "none", 0, fill=ACC_FILL)
        for ref, f in self.fp.items():
            if ref in hide:
                continue
            hl = ref in highlight
            c = ACC if hl else GREY
            w = 1.9 if hl else (0.6 if ref in dim else 0.9)
            for g in f.GraphicalItems():
                if isinstance(g, p.PCB_SHAPE) and g.GetLayer() == p.F_Fab:
                    for line in self.shape_lines(g):
                        svg.poly(line, c, w)
            for pad in f.Pads():
                self.draw_pad(svg, pad, c, hl)
        for e in edges:
            for line in self.shape_lines(e):
                svg.poly(line, INK, 1.6)

    def draw_pad(self, svg, pad, c, hl):
        p = self.p
        try:
            size, shape = pad.GetSize(p.F_Cu), pad.GetShape(p.F_Cu)
        except TypeError:
            size, shape = pad.GetSize(), pad.GetShape()
        cx, cy = self.xy(pad.GetPosition())
        w, h = p.ToMM(size.x) * self.S, p.ToMM(size.y) * self.S
        smd = pad.GetAttribute() == p.PAD_ATTRIB_SMD
        fill = (ACC_FILL if hl else GREY_FILL) if smd else WHITE
        rot = -pad.GetOrientation().AsDegrees()
        if shape == p.PAD_SHAPE_CIRCLE:
            svg.circle(cx, cy, w / 2, c, 0.9, fill=fill)
        else:
            r = min(w, h) / 2 if shape == p.PAD_SHAPE_OVAL else 0.6
            svg.raw(
                f'<rect x="{cx - w / 2:.2f}" y="{cy - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" '
                f'stroke="{c}" stroke-width="0.9" fill="{fill}" transform="rotate({rot:.1f} {cx:.2f} {cy:.2f})"/>'
            )
        if not smd and pad.GetDrillSize().x > 0:
            svg.circle(cx, cy, p.ToMM(pad.GetDrillSize().x) * self.S / 2, c, 0.7, fill=WHITE)

    def compass(self, svg):
        x0, y0 = self.at(self.x0, self.y0)
        x1, y1 = self.at(self.x0 + self.bw, self.y0 + self.bh)
        mid = (x0 + x1) / 2
        svg.text(mid, y1 + 44, "FRONT  (the edge towards the display and the lid's triangle)", 12, GREY, "middle")
        svg.text(mid, y0 - 14, "BACK", 12, GREY, "middle")
        svg.text(x0 + 4, y0 - 14, "← left end", 12, GREY, "start")
        svg.text(x1 - 4, y0 - 14, "right end: mains →", 12, GREY, "end")

    def labels(self, svg, items):
        """items: [(page point it names, text, side 'l'/'r', highlighted)]: labels in the side margins, spread out
        so they don't overlap, each with a leader to its point."""
        x0, _ = self.at(self.x0, self.y0)
        x1, _ = self.at(self.x0 + self.bw, self.y0)
        for side in "lr":
            rows = sorted([it for it in items if it[2] == side], key=lambda it: it[0][1])
            ys, last = [], -1e9
            for (_px, py), text, _, _ in rows:
                gap = 16 * (text.count("\n") + 1) + 4
                y = max(py, last)
                ys.append(y)
                last = y + gap
            overflow = last - (self.svg_h() - 12)
            if overflow > 0:
                ys = [y - overflow for y in ys]
            for ((px, py), text, _, hl), y in zip(rows, ys, strict=True):
                c = ACC if hl else INK
                tx = x0 - 26 if side == "l" else x1 + 26
                elbow = x0 - 12 if side == "l" else x1 + 12
                svg.circle(px, py, 2.6, c, 1, fill=c)
                svg.poly([(px, py), (elbow, y), (tx, y)], c, 1.1)
                lines = text.split("\n")
                svg.text(
                    tx + (-5 if side == "l" else 5),
                    y + 4.5,
                    lines[0],
                    13,
                    c,
                    "end" if side == "l" else "start",
                    "bold" if hl else "normal",
                )
                for i, extra in enumerate(lines[1:]):
                    svg.text(
                        tx + (-5 if side == "l" else 5),
                        y + 4.5 + 15 * (i + 1),
                        extra,
                        11.5,
                        INK,
                        "end" if side == "l" else "start",
                    )

    def svg_w(self):
        return int(self.ML + self.bw * self.S + self.MR)

    def svg_h(self):
        return int(self.MT + self.bh * self.S + self.MB)

    def figure(self, name, highlight=(), labels=(), extra=None, hide=(), badges=(), legend=()):
        """labels: [(ref or (x_mm, y_mm), text, side)]: highlighted if ref is in highlight."""
        svg = Svg(self.svg_w(), self.svg_h())
        smd = [r for r, f in self.fp.items() if all(pd.GetAttribute() == self.p.PAD_ATTRIB_SMD for pd in f.Pads())]
        self.draw(svg, highlight, dim=smd, hide=hide)
        if extra:
            extra(svg, self)
        items = []
        for what, text, side in labels:
            point = self.point(what) if isinstance(what, str) else self.at(*what)
            hl = isinstance(what, str) and what.split(":")[0] in highlight or side.endswith("!")
            items.append((point, text, side, hl))
        items = [(pt, t, s[0], hl) for pt, t, s, hl in items]
        self.labels(svg, items)
        for ref, n in badges:
            x, y = self.point(ref) if isinstance(ref, str) else self.at(*ref)
            svg.badge(x, y, n)
        x1, _ = self.at(self.x0 + self.bw, self.y0)
        for i, text in enumerate(legend):
            y = self.MT + 14 + i * 30
            svg.badge(x1 + 34, y, i + 1)
            svg.text(x1 + 52, y + 4.5, text, 13)
        self.compass(svg)
        svg.save(name)


THT_ORDER = [  # the order the through-hole parts go on: (refs, what), lowest first after the headers
    (("J4", "J5", "J6", "J7"), "pin headers"),
    (("U1",), "ESP32 sockets"),
    (("F1",), "fuse"),
    (("U2",), "RFID reader"),
    (("K1",), "relay"),
    (("PS1",), "power supply"),
    (("J1", "J2", "J3", "J8"), "mains wires"),
    (("T1",), "current transformer"),
]


def board_figures():
    b = Board()

    b.figure(
        "a-board-overview",
        highlight=(),
        labels=[
            ("U1", "U1  ESP32 dev board\n(on sockets, over the RFID reader)", "l"),
            ("U2", "U2  RFID reader (RDM6300)", "l"),
            ("J4", "J4  Display", "l"),
            ("J5", "J5  Stop button", "l"),
            ("J6", "J6  Fault button", "l"),
            ("J7", "J7  Sounder", "l"),
            ("PS1", "PS1  Power supply", "r"),
            ("T1", "T1  Current transformer", "r"),
            ("K1", "K1  Relay", "r"),
            ("F1", "F1  Fuse", "r"),
            ("J2", "J2  N in", "r"),
            ("J8", "J8  N out", "r"),
            ("J1", "J1  L in", "r"),
            ("J3", "J3  L out", "r"),
        ],
    )

    badges = []
    for n, (refs, _) in enumerate(THT_ORDER, 1):
        for r in refs:
            badges.append(((45.55, 100) if r == "U1" else r, n))  # U1's on its left-hand socket row
    badges.append(((70.95, 100), 2))
    b.figure(
        "a-tht-order",
        highlight=[r for refs, _ in THT_ORDER for r in refs],
        badges=badges,
        legend=[
            f"{what[0].upper()}{what[1:]}" + (f" ({', '.join(refs)})" if len(refs) > 1 else f" ({refs[0]})")
            for refs, what in THT_ORDER
        ],
    )

    b.figure(
        "a-headers",
        highlight=("J4", "J5", "J6", "J7"),
        labels=[
            ("J4", "J4  Display: 8 pins", "l"),
            ("J5", "J5  Stop: 2 pins", "l"),
            ("J6", "J6  Fault: 2 pins", "l"),
            ("J7", "J7  Sounder: 2 pins", "l"),
        ],
    )

    def socket_rows(svg, b):
        # the ESP32 module's outline over its sockets, dashed: where it will plug in
        x0, y0 = b.at(45.55 - 1.55, 71.45 - 6.75)
        svg.rect(x0, y0, 28.5 * b.S, 51.8 * b.S, GREY, 1.2, dash="5 4", r=4)
        ax, ay = b.at(45.55 + 12.7, 71.45 - 4.0)
        svg.text(ax, ay, "antenna end", 11, GREY, "middle")

    b.figure(
        "a-esp32-sockets",
        highlight=("U1",),
        labels=[
            ((45.55, 80), "Socket row, 15 way", "l!"),
            ((70.95, 80), "Socket row, 15 way", "r!"),
            ((58.2, 100), "Dashed: the ESP32 board,\nwhich plugs in later", "r"),
        ],
        extra=socket_rows,
    )

    b.figure(
        "a-fuse",
        highlight=("F1",),
        labels=[("F1", "F1  Fuse, F1.6A ceramic\n(lies flat; either way round)", "r")],
    )

    b.figure(
        "a-rdm6300",
        highlight=("U2",),
        labels=[
            ("U2:3", "P1: 5 pins (TX, RX, -, GND, +5V)", "l"),
            ("U2:7", "P3: 3 pins (LED, +5V, GND)", "r"),
            ("U2:cutout", "Cut-out: the module's antenna\nsocket, P2, goes over it", "r"),
        ],
    )

    b.figure(
        "a-relay",
        highlight=("K1",),
        labels=[("K1", "K1  Relay, SRD-05VDC-SL-C\n(its pins fit one way only)", "r")],
    )

    b.figure(
        "a-psu",
        highlight=("PS1",),
        labels=[
            ("PS1", "PS1  Power supply, SM-PLG06A 5 V\nits AC pins at the right-hand end", "r"),
            ("PS1:4", "+Vout", "l"),
            ("PS1:3", "-Vout", "l"),
            ("PS1:1", "AC L", "r"),
            ("PS1:2", "AC N", "r"),
        ],
    )

    def mains_wires(svg, b):
        # the wires as they leave the pads: J1, J3, J2 to the right; J8 back through the CT
        for ref in ("J1", "J3", "J2"):
            x, y = b.centre(ref)
            svg.poly([(x, y), (x + 28, y)], ACC, 5)
        x, y = b.centre("J8")
        cx, cy = b.centre("T1")
        svg.poly([(x, y), (x, cy - 40), (x + 120, cy - 40)], ACC, 5, dash="1 0")
        svg.text(x + 6, cy - 46, "N out's wire goes back through the CT", 11, ACC)

    b.figure(
        "a-mains-wires",
        highlight=("J1", "J2", "J3", "J8"),
        labels=[
            ("J2", "J2  N in: blue", "r"),
            ("J8", "J8  N out: blue, the long one", "r"),
            ("J1", "J1  L in: brown", "r"),
            ("J3", "J3  L out: brown, marked", "r"),
        ],
        extra=mains_wires,
    )

    def ct_wire(svg, b):
        x, y = b.centre("J8")
        cx, cy = b.centre("T1")
        svg.poly([(x, y), (x, cy - 40), (x + 110, cy - 40)], ACC, 5)
        svg.arrow(x - 75, y + 4, x - 75, cy - 22, ACC, 2)
        svg.text(x - 82, (y + cy) / 2 - 4, "thread it\nthrough first", 11, ACC, "end")

    b.figure(
        "a-ct",
        highlight=("T1",),
        labels=[
            ("T1", "T1  Current transformer, ZMCT103C\n(either way round)", "r"),
            ("J8", "J8  N out's wire, through its hole", "r"),
        ],
        extra=ct_wire,
    )

    b.figure(
        "a-esp32-plug",
        highlight=("U1",),
        labels=[
            ((58.2, 69.5), "Antenna end: towards the back edge", "r!"),
            ((58.2, 117.5), "USB socket: towards the front", "r!"),
        ],
        extra=socket_rows,
    )

    b.figure(
        "a-plugs",
        highlight=("J4", "J5", "J6", "J7"),
        labels=[
            ("J4", "J4  Display loom (8 wires, by colour)", "l"),
            ("J5", "J5  Stop: red button", "l"),
            ("J6", "J6  Fault: blue button", "l"),
            ("J7", "J7  Sounder", "l"),
        ],
    )


# ---- Line drawings ----------------------------------------------------------------------------------------------


def box_page(x, y, ox, oy, s):
    """The box's coordinates (layout.scad's: x along it, y across, front at -y) to the page, seen from above."""
    return ox + (x + 65) * s, oy + (42.5 - y) * s


def flash_usb():
    svg = Svg(900, 330)
    # the computer
    svg.rect(60, 40, 220, 145, INK, 1.8, r=8)
    svg.rect(72, 52, 196, 121, GREY, 1, fill=GREY_FILL)
    for i, w in enumerate((150, 120, 170, 90)):
        svg.line(84, 72 + 18 * i, 84 + w, 72 + 18 * i, GREY, 3)
    svg.poly([(50, 190), (290, 190), (310, 210), (30, 210)], INK, 1.8, closed=True)
    svg.rect(296, 196, 10, 8, INK, 1.2)
    # the cable
    svg.path("M 306 200 C 380 200 380 178 470 178", INK, 4)
    svg.path("M 306 200 C 380 200 380 178 470 178", WHITE, 1.4)
    # the ESP32 board, USB end at the left
    svg.rect(495, 95, 300, 165, INK, 1.8, r=6)
    svg.rect(470, 164, 28, 28, INK, 1.8, fill=WHITE, r=5)
    for i in range(15):
        x = 545 + i * 15.7
        svg.circle(x, 106, 3.4, GREY, 1)
        svg.circle(x, 249, 3.4, GREY, 1)
    svg.rect(675, 120, 95, 115, GREY, 1.2, r=2)
    svg.text(722, 182, "ESP32", 12, GREY, "middle")
    svg.poly([(780, 125), (788, 125), (788, 145), (780, 145), (780, 165), (788, 165), (788, 185)], GREY, 1.2)
    svg.rect(508, 118, 18, 18, INK, 1.2)
    svg.circle(517, 127, 5, INK, 1.2)
    svg.rect(508, 219, 18, 18, ACC, 2, fill=ACC_FILL)
    svg.circle(517, 228, 5, ACC, 1.6)
    svg.leader(517, 127, 440, 70, "EN: restarts the board", INK)
    svg.leader(517, 237, 440, 290, "BOOT: hold it down if the computer\nwaits at 'Connecting...'", ACC)
    svg.text(380, 238, "a USB-C cable that carries data\n(a charge-only cable won't work)", 12, INK, "middle")
    svg.text(170, 240, "a computer with a copy of the\nrepository, and uv installed", 12, INK, "middle")
    svg.text(722, 82, "antenna end", 11, GREY, "middle")
    svg.save("a-flash-usb")


def solder_joints():
    svg = Svg(900, 300)
    titles = [
        ("Good: a smooth cone,\nthe pad covered", True),
        ("Too little: the pad\nshows round the pin", False),
        ("Too much: a ball, the\npad can't be seen", False),
        ("Bridged: joined to\nthe next pin", False),
    ]
    for i, (title, ok) in enumerate(titles):
        x0 = 20 + i * 220
        cx = x0 + 100
        # the board, its underside up: we solder from underneath
        svg.rect(x0 + 10, 150, 180, 16, GREY, 1, fill=GREY_FILL)
        svg.rect(x0 + 10, 166, 180, 26, GREY, 1, dash="4 3")  # the header's plastic, on the other side
        pins = [cx] if i < 3 else [cx - 30, cx + 30]
        for px in pins:
            svg.rect(px - 9, 146, 18, 4, INK, 1, fill=INK)  # the pad
            svg.rect(px - 3, 120, 6, 90, INK, 1.2, fill=WHITE)  # the pin
        c, w = (ACC, 2) if ok else (INK, 1.6)
        fill = ACC_FILL if ok else GREY_FILL
        if i == 0:
            svg.path(
                f"M {cx - 11} 146 Q {cx - 3} 146 {cx - 3} 130 L {cx + 3} 130 Q {cx + 3} 146 {cx + 11} 146 Z", c, w, fill
            )
            svg.dim(cx + 26, 146, cx + 26, 120, "1 to 1.5 mm", INK, -8, 11)
            svg.line(cx + 6, 120, cx + 30, 120, GREY, 0.8)
        elif i == 1:
            svg.path(
                f"M {cx - 5} 146 Q {cx - 3} 140 {cx - 3} 136 L {cx + 3} 136 Q {cx + 3} 140 {cx + 5} 146 Z", c, w, fill
            )
        elif i == 2:
            svg.circle(cx, 132, 15, c, w, fill)
        else:
            svg.path(f"M {cx - 40} 146 Q {cx - 34} 128 {cx} 132 Q {cx + 34} 128 {cx + 40} 146 Z", c, w, fill)
        svg.tick(x0 + 22, 40, ok)
        svg.text(x0 + 40, 36, title, 12.5, INK)
    svg.text(
        20,
        228,
        "The board is drawn underside up, as you solder it; the header's plastic (dashed) is on the other side.",
        12,
        GREY,
    )
    svg.text(
        20,
        250,
        "Heat the pad and the pin together for a second or two, then feed in solder; it should flow round on its own.",
        12,
        GREY,
    )
    svg.save("a-solder-joints")


def header_square():
    svg = Svg(860, 300)
    for i, ok in enumerate((False, True)):
        x0 = 40 + i * 420
        svg.rect(x0, 200, 300, 16, GREY, 1, fill=GREY_FILL)
        svg.text(x0 + 150, 236, "board", 11, GREY, "middle")
        # the header: plastic on the board, long pins up
        lean = 0 if ok else 0.16
        base_x = x0 + 70
        c = ACC if ok else INK
        svg.poly(
            [(base_x, 200), (base_x + 120, 200), (base_x + 120 + 25 * lean, 175), (base_x + 25 * lean, 175)],
            c, 1.8, fill=ACC_FILL if ok else GREY_FILL, closed=True,
        )  # fmt: skip
        for k in range(5):
            px = base_x + 12 + k * 24
            svg.line(px, 216, px, 228, GREY, 3)
            svg.line(px + 25 * lean, 175, px + 110 * lean + 25 * lean * 0, 90, c, 3)
        # the square, against the pins
        sx = base_x + 150
        svg.poly(
            [(sx, 200), (sx + 60, 200), (sx + 60, 192), (sx + 8, 192), (sx + 8, 80), (sx, 80)],
            INK,
            1.4,
            fill=WHITE,
            closed=True,
        )
        svg.text(sx + 18, 120, "square", 11, GREY)
        svg.tick(x0 + 20, 70, ok)
        svg.text(x0 + 40, 66, "Leaning: the plug won't fit" if not ok else "Square to the board", 13, INK)
    svg.text(
        40,
        270,
        "Solder one pin, check it against a small square (or the jig), reheat that pin to adjust, then the rest.",
        12.5,
        INK,
    )
    svg.save("a-header-square")


def fuse_bend():
    svg = Svg(780, 270)
    s = 12
    cx, top = 390, 190
    svg.rect(60, top, 660, 19, GREY, 1, fill=GREY_FILL)
    svg.text(70, top + 38, "board", 11, GREY)
    body_l, body_r = cx - 5 * s, cx + 5 * s
    svg.rect(body_l, top - 36, 10 * s, 36, ACC, 2, fill=ACC_FILL, r=6)
    svg.text(cx, top - 14, "F1.6A", 12, ACC, "middle", "bold")
    holes = (cx - 7.62 * s, cx + 7.62 * s)
    for side, hx in ((-1, holes[0]), (1, holes[1])):
        end = body_l if side < 0 else body_r
        svg.poly([(end, top - 18), (hx - side * 6, top - 18), (hx, top - 10), (hx, top + 30)], INK, 3)
    svg.dim(body_l, top - 70, body_r, top - 70, "10 mm", INK, -10)
    svg.line(body_l, top - 40, body_l, top - 76, GREY, 0.8)
    svg.line(body_r, top - 40, body_r, top - 76, GREY, 0.8)
    svg.dim(body_r, top - 46, holes[1], top - 46, "", INK, -10, 11)
    svg.text(holes[1] + 8, top - 42, "2.6 mm", 11, INK)
    svg.line(holes[1], top - 22, holes[1], top - 58, GREY, 0.8)
    svg.dim(holes[0], top + 52, holes[1], top + 52, "15.24 mm between the leads (the holes)", INK, 16)
    svg.text(
        390,
        28,
        "Bend each lead 2.6 mm from the body, gripping the lead with pliers between the bend and the body:",
        12.5,
        INK,
        "middle",
    )
    svg.text(390, 46, "never bend it against the ceramic end cap. Lie it flat on the board.", 12.5, INK, "middle")
    svg.save("a-fuse-bend")


def rdm_side():
    svg = Svg(880, 400, dx=80)
    top = 230
    # our board, with the cut-out
    svg.rect(60, top, 500, 14, GREY, 1, fill=GREY_FILL)
    svg.rect(630, top, 190, 14, GREY, 1, fill=GREY_FILL)
    svg.text(70, top + 32, "our board", 11, GREY)
    svg.text(595, top + 32, "cut-out", 11, ACC, "middle")
    # the RDM6300, on its own header
    svg.rect(150, top - 20, 30, 20, ACC, 1.6, fill=ACC_FILL)  # P1/P3's plastic, on our board
    for k in range(2):
        svg.line(158 + k * 14, top - 34, 158 + k * 14, top + 24, ACC, 2.4)
    svg.rect(140, top - 34, 500, 14, ACC, 1.8, fill=ACC_FILL)
    for x, w, h in ((230, 60, 10), (330, 40, 7), (420, 70, 12), (520, 30, 8)):
        svg.rect(x, top - 34 - h, w, h, ACC, 1.2)
    svg.text(300, top - 62, "RDM6300: its parts up", 12, ACC, "middle", "bold")
    # P2, under the module, over the cut-out
    svg.rect(580, top - 20, 30, 10, ACC, 1.4, fill=ACC_FILL)
    for k in range(2):
        svg.line(588 + k * 14, top - 10, 588 + k * 14, top + 4, ACC, 2.4)
    # the plug, from below
    svg.rect(575, top + 22, 40, 34, INK, 1.8, fill=WHITE, r=3)
    svg.path(f"M 588 {top + 56} C 588 {top + 100} 520 {top + 110} 420 {top + 110}", INK, 2.2)
    svg.path(f"M 602 {top + 56} C 602 {top + 106} 520 {top + 116} 420 {top + 116}", INK, 2.2)
    svg.arrow(650, top + 90, 650, top + 30, ACC, 2.2)
    svg.text(660, top + 70, "push the antenna's plug up\nonto P2, through the cut-out", 12, ACC)
    svg.text(
        415, top + 140, "the antenna's lead runs under the board,\nin the frame's channel, to the back", 12, INK, "end"
    )
    # the ESP32 above, dashed
    svg.rect(110, 90, 560, 12, GREY, 1.2, dash="5 4")
    svg.rect(110, 102, 18, top - 102, GREY, 1, dash="5 4")
    svg.rect(652, 102, 18, top - 102, GREY, 1, dash="5 4")
    svg.text(390, 82, "the ESP32 board, on its sockets, goes over it later", 12, GREY, "middle")
    svg.leader(165, top - 10, 60, top - 90, "header plastic\non our board", ACC, 12)
    svg.save("a-rdm6300-side")


def fillet(x, y, d):
    """A solder fillet round a pin at x, on a board face at y, rising in direction d (-1: up the page)."""
    return (
        f"M {x - 12} {y} Q {x - 5} {y + 4 * d} {x - 4} {y + 14 * d} "
        f"L {x + 4} {y + 14 * d} Q {x + 5} {y + 4 * d} {x + 12} {y} Z"
    )


def psu_pins():
    svg = Svg(960, 360, dx=110)
    ours = 250
    svg.rect(60, ours, 700, 22, GREY, 1, fill=GREY_FILL)
    svg.text(70, ours + 42, "our board", 11, GREY)
    psu = ours - 35 - 22
    svg.rect(110, psu, 600, 22, INK, 1.6, fill=WHITE)
    svg.text(410, psu - 70, "power supply (SM-PLG06A)", 13, INK, "middle", "bold")
    for x, w, h in ((150, 90, 60), (290, 120, 50), (450, 60, 40), (560, 90, 55)):
        svg.rect(x, psu - h, w, h, GREY, 1.2)
    for x in (200, 330, 470, 600):  # its parts underneath, clear of our board
        svg.rect(x, psu + 22, 40, 20, GREY, 1)
    svg.dim(270, psu + 42, 270, ours, "about 1 mm", INK, 8, 11)
    for x in (140, 680):
        svg.rect(x - 14, psu + 22, 28, 35, ACC, 1.8, fill=ACC_FILL)  # the plastic
        svg.rect(x - 4, psu - 58, 8, 58 + 22 + 35 + 22 + 20, ACC, 1.4, fill=WHITE)  # the pin
        svg.path(fillet(x, psu, -1), ACC, 1.6, ACC_FILL)
        svg.path(fillet(x, ours + 22, 1), ACC, 1.6, ACC_FILL)
        svg.line(x - 14, psu - 22, x + 14, psu - 22, INK, 1, dash="3 3")
    svg.leader(694, psu + 40, 760, psu + 70, "header pin's plastic:\n2.5 mm, sets the gap", ACC, 12)
    svg.leader(684, psu - 20, 760, psu - 40, "trim here,\nafter soldering", INK, 12)
    svg.leader(150, psu - 8, 60, psu - 50, "solder on top of\nits board", ACC, 12, "end")
    svg.leader(150, ours + 32, 60, ours + 70, "and under ours", ACC, 12, "end")
    svg.save("a-psu-pins")


def wire_prep():
    svg = Svg(880, 230)
    y = 110
    svg.rect(190, y - 8, 520, 16, INK, 1.6, fill=WHITE, r=3)
    svg.text(450, y + 4, "insulation", 11, GREY, "middle")
    svg.rect(150, y - 5, 40, 10, ACC, 1.6, fill=ACC_FILL)
    for k in range(5):
        svg.line(152 + 8 * k, y - 4, 158 + 8 * k, y + 4, ACC, 1)
    svg.rect(710, y - 5, 90, 10, ACC, 1.6, fill=ACC_FILL)
    svg.dim(150, y - 30, 190, y - 30, "4 mm", INK, -8, 12)
    svg.dim(710, y - 30, 800, y - 30, "11 mm", INK, -8, 12)
    svg.text(170, y + 44, "board end: twist the\nstrands, solder in the pad", 12, INK, "middle")
    svg.text(755, y + 44, "lever block end:\nnot tinned", 12, INK, "middle")
    svg.rect(222, y - 9, 10, 18, ACC, 0, fill=ACC)
    svg.rect(668, y - 9, 10, 18, ACC, 0, fill=ACC)
    svg.text(
        450, y + 44, "L out only: a band of tape or sleeve near each end,\nto tell it from L in", 12, ACC, "middle"
    )
    svg.text(
        450,
        34,
        "Length: as the table. Strip with a stripper set for the wire: no nicked or cut strands.",
        12.5,
        INK,
        "middle",
    )
    svg.save("a-wire-prep")


LEVER_POLES = [  # top to bottom as the block lies in the box: lever, front end, back end; 'b' board wire, 'f' field
    ("blue", ("f", "Machine N: blue"), ("b", "N out, from J8 through the CT")),
    ("green", ("f", "Supply N: blue"), ("b", "N in, from J2")),
    ("yellow", ("f", "Supply earth: green/yellow"), ("f", "Machine earth: green/yellow")),
    ("orange", ("b", "L out, from J3 (marked)"), ("f", "Machine L: brown")),
    ("red", ("b", "L in, from J1"), ("f", "Supply L: brown")),
]


def lever_block(name, show):
    """The lever block's five poles and what goes in each end. show: 'b' highlights the board's wires (fitted
    when the reader is built), 'f' the wires from the supply and the machine (fitted when it's installed)."""
    svg = Svg(940, 560)
    x0, x1, y0, row = 340, 600, 90, 56
    svg.text(x0 - 20, 50, "FRONT end", 14, INK, "end", "bold")
    svg.text(x0 - 20, 68, "towards the cable entries", 12, GREY, "end")
    svg.text(x1 + 20, 50, "BACK end", 14, INK, "start", "bold")
    svg.text(x1 + 20, 68, "towards the back wall", 12, GREY, "start")
    svg.rect(x0, y0, x1 - x0, row * 5, INK, 2, fill=WHITE, r=8)
    for i, (lever, front, back) in enumerate(LEVER_POLES):
        y = y0 + row * i + row / 2
        if i:
            svg.line(x0, y0 + row * i, x1, y0 + row * i, GREY, 1)
        svg.text((x0 + x1) / 2, y + 5, f"{lever} lever", 14, INK, "middle")
        for (kind, text), hx, d in ((front, x0, -1), (back, x1, 1)):
            hl = kind == show
            c = ACC if hl else GREY
            svg.circle(hx, y, 9, INK, 1.4, fill=WHITE)
            svg.line(hx + d * 9, y, hx + d * 70, y, c, 5 if hl else 3)
            label = text + ("" if hl else ("  (already in)" if kind == "b" else "  (at installation)"))
            svg.text(
                hx + d * 78,
                y + 5,
                label,
                13,
                c if hl else GREY,
                "start" if d > 0 else "end",
                "bold" if hl else "normal",
            )
    svg.text((x0 + x1) / 2, y0 - 14, "top of the block, as it lies in the box", 11, GREY, "middle")
    svg.text((x0 + x1) / 2, y0 + row * 5 + 22, "bottom, on the frame", 11, GREY, "middle")
    # how it lies: the box's right-hand end, seen from the front
    bx, by = 90, 440
    svg.text(bx - 30, by - 22, "How it lies, seen from the front of the box:", 12.5, INK)
    svg.line(bx - 30, by + 95, bx + 250, by + 95, GREY, 1.4)
    svg.text(bx + 250, by + 110, "floor", 11, GREY, "end")
    svg.rect(bx - 30, by + 30, 70, 12, GREY, 1, fill=GREY_FILL)
    svg.text(bx + 5, by + 24, "PCB", 11, GREY, "middle")
    svg.rect(bx + 50, by - 5, 50, 95, INK, 1.6, fill=WHITE, r=4)
    for k in range(5):
        svg.circle(bx + 62, by + 5 + k * 18, 5, INK, 1.2)
        svg.line(bx + 100, by + 5 + k * 18, bx + 112, by + 5 + k * 18, INK, 3)
    svg.text(bx + 122, by + 9, "blue lever at the top", 11.5, INK)
    svg.text(bx + 122, by + 81, "red lever at the bottom", 11.5, INK)
    svg.text(bx + 122, by + 45, "levers face the right-hand end", 11.5, INK)
    svg.text(560, by - 22, "Live: red and orange (brown wires)", 12.5, INK)
    svg.text(560, by, "Neutral: green and blue (blue wires)", 12.5, INK)
    svg.text(560, by + 22, "Earth: yellow (green/yellow wires)", 12.5, INK)
    svg.text(560, by + 52, "The board's wires come in at the end", 12, GREY)
    svg.text(560, by + 68, "nearest their pads; each pole joins one", 12, GREY)
    svg.text(560, by + 84, "wire at the front to one at the back.", 12, GREY)
    svg.save(name)


def crimp():
    svg = Svg(920, 560)

    def terminal(x, y, closed):
        """A crimp socket side on, its open end to the left: socket, wire wings, insulation wings."""
        svg.rect(x, y - 14, 90, 28, INK, 1.8, fill=WHITE, r=3)
        svg.line(x + 90, y + 10, x + 112, y + 10, INK, 1.8)
        for wx, ww, label, ly in ((x + 112, 36, "wire wings", 34), (x + 160, 40, "insulation wings", 52)):
            if closed:
                svg.rect(wx, y - 11, ww, 22, ACC, 2, fill=ACC_FILL, r=6)
            else:
                svg.poly([(wx, y - 24), (wx, y + 12), (wx + ww, y + 12), (wx + ww, y - 24)], INK, 1.8)
                svg.text(wx + ww / 2, y + ly, label, 11, GREY, "middle")

    def wire(x, y, bare=26, length=170):
        svg.rect(x, y - 4, bare, 8, ACC, 1.4, fill=ACC_FILL)
        svg.rect(x + bare, y - 8, length, 16, INK, 1.8, fill=WHITE, r=4)

    # 1 strip
    svg.text(40, 40, "1  Strip 2 to 2.5 mm", 13, INK)
    wire(60, 100)
    svg.dim(60, 72, 86, 72, "", INK)
    svg.text(73, 64, "2.5 mm", 11.5, INK, "middle")
    # 2 lay it in
    svg.text(480, 40, "2  Lay it in: bare wire in the wire wings,\n    insulation in the insulation wings", 13, INK)
    terminal(480, 110, False)
    wire(596, 110, 30, 150)
    # 3 crimp
    svg.text(
        40, 250, "3  Crimp: the tool's smaller jaw on the wire\n    wings, the larger on the insulation wings", 13, INK
    )
    terminal(40, 330, True)
    wire(156, 330, 30, 160)
    # 4 into the housing
    svg.text(
        480, 250, "4  Push it into the housing, wings first side\n    down, until it clicks. Tug it: it stays", 13, INK
    )
    svg.rect(500, 300, 130, 60, INK, 1.8, fill=GREY_FILL, r=3)
    svg.rect(540, 300, 24, 10, INK, 1.4, fill=WHITE)
    svg.text(552, 292, "latch", 11, GREY, "middle")
    svg.rect(630, 322, 190, 16, INK, 1.8, fill=WHITE, r=4)
    svg.arrow(830, 380, 700, 380, ACC, 2.4)
    svg.text(40, 450, "Dupont-style 2.54 mm crimp sockets and 1 x 2 housings, with a crimp tool for them.", 12.5, INK)
    svg.text(
        40,
        472,
        "Practise on spare wire first: a good crimp can't be pulled off by hand, and no strands stick out.",
        12.5,
        INK,
    )
    svg.save("a-crimp")


def button_wiring():
    svg = Svg(920, 330)
    y = 140
    # the button, side on: plunger, bezel, thread, body, tabs
    svg.path(f"M 60 {y - 40} Q 40 {y} 60 {y + 40}", INK, 1.6)
    svg.rect(60, y - 58, 34, 116, INK, 1.8, fill=WHITE, r=4)
    svg.rect(94, y - 42, 14, 84, GREY, 1.2)
    svg.rect(108, y - 40, 90, 80, INK, 1.6, fill=WHITE)
    for k in range(12):
        svg.line(112 + k * 7, y - 40, 116 + k * 7, y + 40, GREY, 0.8)
    svg.rect(198, y - 34, 60, 68, INK, 1.6, fill=WHITE)
    for ty in (y - 23, y + 23):
        svg.rect(258, ty - 5, 30, 10, INK, 1.4, fill=WHITE)
        svg.circle(278, ty, 3, INK, 1)
    svg.text(130, y + 80, "button (seen from the side)", 11, GREY, "middle")
    # the wires, with heat shrink over each tab
    for k, ty in enumerate((y - 23, y + 23)):
        svg.rect(262, ty - 9, 64, 18, ACC, 1.8, fill=ACC_FILL, r=4)
        yy = y + (6 if k == 0 else -6)
        svg.path(f"M 326 {ty} C 400 {ty} 420 {yy} 480 {yy} L 720 {yy}", INK, 2.4)
    svg.text(294, y - 46, "heat shrink over each tab", 12, ACC, "middle")
    svg.text(600, y - 22, "twist the pair loosely", 11, GREY, "middle")
    # the plug
    svg.rect(720, y - 18, 44, 36, INK, 1.8, fill=GREY_FILL, r=2)
    svg.text(742, y + 40, "2-way plug", 11, GREY, "middle")
    svg.rect(780, y - 13, 70, 26, ACC, 1.6, fill=WHITE, r=3)
    svg.text(815, y + 5, "STOP", 13, ACC, "middle", "bold")
    svg.text(815, y + 40, "label it", 11, GREY, "middle")
    steps = (
        "1  Slide a piece of heat shrink onto each wire first.",
        "2  Hook the wire through the tab's hole and solder it.",
        "3  Slide the heat shrink over the tab and shrink it.",
        "4  Crimp the other ends into a 2-way plug (either way round).",
    )
    for i, s in enumerate(steps):
        svg.text(40, 240 + 20 * i, s, 12.5, INK)
    svg.save("a-button-wiring")


def piezo():
    svg = Svg(820, 250)
    cx, cy = 140, 125
    svg.circle(cx, cy, 95, INK, 1.8, fill=WHITE)
    svg.circle(cx, cy, 70, GREY, 1.2, fill=GREY_FILL)
    svg.circle(cx + 10, cy - 20, 6, INK, 1, fill=GREY)
    svg.circle(cx + 70, cy + 50, 6, INK, 1, fill=GREY)
    svg.path(f"M {cx + 10} {cy - 20} C {cx + 120} {cy - 30} 380 120 600 120", INK, 2.4)
    svg.path(f"M {cx + 70} {cy + 50} C {cx + 140} {cy + 40} 380 132 600 132", INK, 2.4)
    svg.rect(600, 108, 44, 36, ACC, 1.8, fill=ACC_FILL, r=2)
    svg.text(622, 170, "2-way plug", 12, ACC, "middle")
    svg.text(cx, 240, "27 mm disc: glued in by its rim only", 12, INK, "middle")
    svg.text(400, 90, "trim the wires to length, then crimp", 12, INK, "middle")
    svg.save("a-piezo")


def lens_seal():
    svg = Svg(880, 340)
    s = 20
    lid_top, lid_bot = 120, 160  # 2 mm
    svg.rect(60, lid_top, 330, lid_bot - lid_top, INK, 1.8, fill=GREY_FILL)
    svg.text(80, lid_top + 25, "lid", 12, INK)
    # the seal: in the hole, round the lens's edge, with its lip under the lid
    seal = [
        (390, lid_top), (418, lid_top), (418, lid_top + 6), (404, lid_top + 6), (404, lid_top + 20),
        (418, lid_top + 20), (418, lid_bot + 12), (350, lid_bot + 12), (350, lid_bot), (390, lid_bot),
    ]  # fmt: skip
    svg.poly(seal, ACC, 2, fill=ACC_FILL, closed=True)
    svg.rect(404, lid_top + 6, 420, 14, INK, 1.6, fill=WHITE)  # the lens
    svg.text(640, lid_top + 17, "polycarbonate lens", 11.5, INK, "middle")
    # the display below
    disp = lid_bot + 0.8 * s
    svg.rect(300, disp, 524, 26, GREY, 1.2, fill=GREY_FILL)
    svg.text(640, disp + 18, "display glass", 11.5, GREY, "middle")
    svg.dim(250, lid_bot, 250, disp, "0.8 mm", INK, 10, 12)
    svg.line(240, lid_bot, 300, lid_bot, GREY, 0.8, dash="3 3")
    svg.line(240, disp, 300, disp, GREY, 0.8, dash="3 3")
    svg.leader(
        372,
        lid_bot + 8,
        300,
        270,
        "TPU seal: its lip must be thinner than the gap,\nso it doesn't press on the display",
        ACC,
        12,
        "end",
    )
    svg.leader(410, lid_top + 3, 470, 60, "flush with the outside", INK, 12)
    svg.arrow(700, 300, 700, disp + 34, ACC, 2.2)
    svg.text(690, 292, "fitted from inside the lid", 12, ACC, "end")
    svg.text(60, 40, "OUTSIDE", 12, GREY)
    svg.text(60, 300, "INSIDE", 12, GREY)
    svg.save("a-lens-seal")


def button_lid():
    svg = Svg(960, 350, dx=60)
    cx, cy, r = 170, 160, 70
    flat = 0.928 * r  # the flat, 6.45 from the centre of a 13.9 shoulder
    a = math.degrees(math.acos(flat / r))
    x1, y1 = cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a))
    svg.path(f"M {x1:.1f} {y1:.1f} A {r} {r} 0 1 0 {x1:.1f} {2 * cy - y1:.1f} Z", ACC, 2.4, ACC_FILL)
    svg.text(cx, cy + 5, "hole in the lid", 12, ACC, "middle")
    svg.arrow(cx + r + 50, cy, cx + flat + 6, cy, INK, 1.6)
    svg.text(cx + r + 56, cy - 6, "the flat: towards the\nright-hand end of the lid", 12, INK)
    svg.curved_arrow(cx, cy, r + 22, 160, 110, INK, 1.6)
    svg.text(cx, cy + r + 44, "turn the button until its shoulder drops into the hole", 12, INK, "middle")
    svg.text(cx, 40, "Seen from outside the lid", 12.5, INK, "middle", "bold")
    # side view: bezel above the lid, washer and nut below
    x0 = 560
    svg.text(x0 + 100, 40, "Side on", 12.5, INK, "middle", "bold")
    svg.rect(x0, 150, 200, 14, INK, 1.6, fill=GREY_FILL)
    svg.text(x0 + 210, 162, "lid", 11, GREY)
    svg.path(f"M {x0 + 60} 122 Q {x0 + 100} 100 {x0 + 140} 122", INK, 1.6)
    svg.rect(x0 + 50, 122, 100, 28, INK, 1.6, fill=WHITE, r=3)
    svg.rect(x0 + 72, 164, 56, 100, INK, 1.2, fill=WHITE)
    svg.rect(x0 + 55, 200, 90, 8, ACC, 1.6, fill=ACC_FILL)
    svg.rect(x0 + 58, 220, 84, 14, ACC, 1.6, fill=ACC_FILL)
    svg.arrow(x0 + 170, 260, x0 + 170, 214, ACC, 2)
    svg.leader(x0 + 145, 204, x0 + 230, 196, "washer", ACC, 12)
    svg.leader(x0 + 142, 227, x0 + 230, 232, "nut: finger tight,\nthen a quarter turn", ACC, 12)
    svg.save("a-button-lid")


def lid_plan():
    s, ox, oy = 4.6, 40, 50
    svg = Svg(940, int(oy + 85 * s + 60))

    def p(x, y):
        return box_page(x, y, ox, oy, s)

    x0, y0 = p(-65, 42.5)
    svg.rect(x0, y0, 130 * s, 85 * s, INK, 2, fill=WHITE, r=7.5 * s)
    lx0, ly0 = p(-59, 36.5)
    svg.rect(lx0, ly0, 24.3 * s, 18.3 * s, GREY, 1.2, dash="5 4")
    wx, wy = p(-23 - 25.3, -21 + 12.9)
    svg.rect(wx, wy, 50.6 * s, 25.7 * s, ACC, 2.2, fill=ACC_FILL, r=4)
    for y in (23.5, 28.5):
        hx, hy = p(-31.7 - 2.2, y + 1.7)
        svg.rect(hx, hy, 4.4 * s, 3.4 * s, INK, 1.4)
    for y, label in ((-28, "Stop: red"), (-8, "Fault: blue")):
        bx, by = p(51.4, y)
        svg.circle(bx, by, 8.75 * s, INK, 1.8)
        svg.circle(bx, by, 5.9 * s, INK, 1.2)
        svg.leader(bx + 8.75 * s, by, x0 + 130 * s + 40, by, label, INK, 13)
    cx, cy = p(-23, -21)
    svg.leader(cx + 25 * s, cy + 6 * s, x0 + 130 * s + 40, cy + 75, "Display window: lens and seal", ACC, 13)
    hx, hy = p(-31.7, 26)
    svg.leader(hx + 2.2 * s, hy, x0 + 130 * s + 40, hy - 60, "Light pipes: relay (front), power", INK, 13)
    rx, ry = p(-46.8, 33)
    svg.leader(rx, ry, x0 + 130 * s + 40, hy - 100, "Label recess: tap the fob here", INK, 13)
    svg.text(x0 + 65 * s, y0 + 85 * s + 30, "FRONT", 12, GREY, "middle")
    svg.text(x0 + 65 * s, y0 - 14, "The lid from outside: front edge at the bottom", 12.5, INK, "middle")
    svg.save("a-lid-plan")


def hinge():
    svg = Svg(900, 330)
    x0, w, gap, y = 150, 56, 4, 150
    svg.rect(x0 - 20, y + 22, 9 * (w + gap) + 30, 60, GREY, 1.2, fill=GREY_FILL)
    svg.text(x0 - 30, y + 58, "deck", 12, GREY, "end")
    svg.rect(x0 - 20, y - 82, 9 * (w + gap) + 30, 60, INK, 1.4, fill=WHITE)
    svg.text(x0 - 30, y - 46, "flap", 12, INK, "end")
    for i in range(9):
        kx = x0 + i * (w + gap)
        deck = i % 2 == 0
        svg.rect(kx, y - 18, w, 36, INK, 1.6, fill=GREY_FILL if deck else WHITE, r=10)
        if deck:
            svg.rect(kx + 8, y + 18, w - 16, 6, GREY, 1, fill=GREY_FILL)
        else:
            svg.rect(kx + 8, y - 24, w - 16, 6, INK, 1, fill=WHITE)
    end = x0 + 9 * (w + gap) - gap
    svg.line(x0 - 70, y, end + 20, y, ACC, 3.2, dash="10 5")
    svg.poly(
        [(x0 - 150, y - 4), (x0 - 70, y - 4), (x0 - 60, y), (x0 - 70, y + 4), (x0 - 150, y + 4)],
        ACC,
        1.6,
        fill=ACC_FILL,
        closed=True,
    )
    svg.text(x0 - 110, y - 14, "1.8 mm drill", 12, ACC, "middle")
    svg.text(
        (x0 + end) / 2, y - 100, "nine knuckles, 36 mm: five on the deck (grey), four on the flap", 12, INK, "middle"
    )
    steps = (
        "1  Fit the flap's four knuckles between the deck's five.",
        "2  Run the drill through all nine by hand (a pin vice), to clear the hole: the prints come out tight.",
        "3  Push in a 36 mm length of 1.75 mm filament. Trim it flush; the flap should swing freely.",
    )
    for i, s in enumerate(steps):
        svg.text(60, 268 + 20 * i, s, 12.5, INK)
    svg.save("a-hinge")


def exploded():
    svg = Svg(1060, 640)
    left, right = 90, 590

    def label(y, n, text, hl=False):
        if n is not None:
            svg.badge(right + 40, y, n, ACC if hl else INK)
        svg.text(right + 58, y + 5, text, 13, INK)

    # the lid
    svg.rect(left, 70, right - left, 18, INK, 1.8, fill=WHITE, r=6)
    svg.rect(left + 430, 52, 34, 18, INK, 1.4, r=4)
    svg.rect(left + 90, 70, 160, 6, ACC, 1.4, fill=ACC_FILL)
    label(78, None, "Lid: buttons, lens and seal fitted")
    # the deck
    svg.rect(left + 10, 200, 380, 12, INK, 1.6, fill=WHITE)
    svg.rect(left + 30, 186, 200, 14, INK, 1.4, fill=WHITE)
    svg.text(left + 130, 182, "display", 11, GREY, "middle")
    svg.rect(left + 250, 192, 130, 8, INK, 1.2)
    svg.text(left + 315, 186, "antenna", 11, GREY, "middle")
    svg.circle(left + 392, 206, 6, INK, 1.4)
    svg.rect(left + 398, 200, 92, 12, INK, 1.6, fill=WHITE)
    svg.text(left + 445, 194, "flap", 11, GREY, "middle")
    label(204, 6, "Deck, with the flap and display (4); antenna (7)")
    # the board
    svg.rect(left + 20, 330, 360, 8, INK, 1.6, fill=GREY_FILL)
    for x, w, h in ((30, 110, 36), (170, 130, 26), (310, 60, 30)):
        svg.rect(left + x, 330 - h, w, h, INK, 1.2, fill=WHITE)
    svg.text(left + 85, 318, "ESP32", 11, GREY, "middle")
    svg.text(left + 235, 322, "power supply", 11, GREY, "middle")
    svg.rect(left + 400, 312, 60, 40, INK, 1.4, fill=WHITE, r=3)
    svg.text(left + 430, 366, "lever block", 11, GREY, "middle")
    label(330, 2, "Board, dropped into the frame; ESP32 (3)")
    # the lower frame
    frame = [
        (left + 8, 470), (left + 8, 420), (left + 30, 420), (left + 30, 460),
        (right - 30, 460), (right - 30, 420), (right - 8, 420), (right - 8, 470),
    ]  # fmt: skip
    svg.poly(frame, INK, 1.6, fill=WHITE, closed=True)
    svg.circle(left + 80, 440, 14, ACC, 1.6, fill=ACC_FILL)
    svg.text(left + 80, 412, "sounder", 11, ACC, "middle")
    label(445, 1, "Lower frame, with the sounder glued in", True)
    # the box
    svg.poly([(left - 10, 520), (left - 10, 610), (right + 10, 610), (right + 10, 520)], INK, 2.2)
    svg.text((left + right) / 2, 600, "box", 12, GREY, "middle")
    label(565, 9, "Into the box, last")
    for y0, y1 in ((96, 176), (220, 290), (360, 410), (478, 516)):
        svg.arrow(left - 40, y0, left - 40, y1, ACC, 2)
    svg.text(
        left + 250,
        30,
        "Seen from the front. Numbers: the steps in section 6",
        12,
        GREY,
        "middle",
    )
    svg.save("a-exploded")


def pcb_drop():
    svg = Svg(880, 330)
    floor = 260
    # the frame: front wall with its lip at the left, a clip at the back on the right
    front = [
        (80, floor), (80, 120), (104, 120), (104, 150), (130, 150), (130, 158),
        (104, 158), (104, 186), (130, 186), (130, 194), (104, 194), (104, floor),
    ]  # fmt: skip
    back = [
        (760, floor), (760, 130), (746, 130), (736, 146), (746, 160),
        (746, 186), (726, 186), (726, 194), (746, 194), (746, floor),
    ]  # fmt: skip
    svg.poly(front, INK, 1.6, fill=GREY_FILL, closed=True)
    svg.poly(back, INK, 1.6, fill=GREY_FILL, closed=True)
    svg.line(60, floor, 800, floor, GREY, 1.4)
    svg.text(92, floor + 22, "front", 12, GREY, "middle")
    svg.text(752, floor + 22, "back", 12, GREY, "middle")
    # the board: final position dashed, tilted on its way in
    svg.rect(106, 158, 638, 28, GREY, 1, dash="5 4")
    a = -9
    svg.raw(f'<g transform="rotate({a} 110 172)">')
    svg.rect(110, 158, 636, 28 * 0 + 14, ACC, 2, fill=ACC_FILL)
    svg.raw("</g>")
    svg.arrow(690, 40, 690, 90, ACC, 2.4)
    svg.text(170, 250, "1  front edge in under the lip", 12.5, ACC)
    svg.text(520, 30, "2  press the back edge down\n    past the clips: they click", 12.5, ACC)
    svg.leader(740, 146, 820, 100, "clip", INK, 12)
    svg.leader(118, 154, 60, 80, "lip", INK, 12, "end")
    svg.text(430, 212, "dashed: where it ends up", 11, GREY, "middle")
    svg.save("a-pcb-drop")


def j4_colours():
    svg = Svg(880, 240)
    names = ["BUSY", "RES", "DC", "CS", "SCL", "SDA", "GND", "VCC"]
    codes = ["VT", "OG", "WH", "BU", "GN", "YE", "BK", "RD"]
    colours = ["violet", "orange", "white", "blue", "green", "yellow", "black", "red"]
    x0, pitch, y = 160, 82, 120
    svg.rect(x0 - 40, y - 22, pitch * 8, 44, INK, 1.8, fill=GREY_FILL, r=3)
    for i in range(8):
        x = x0 + i * pitch
        if i == 0:
            svg.rect(x - 9, y - 9, 18, 18, ACC, 2)
        svg.circle(x, y, 6, INK, 1.4, fill=WHITE)
        svg.text(x, y - 36, names[i], 12.5, INK, "middle", "bold")
        svg.text(x, y + 46, codes[i], 14, ACC, "middle", "bold")
        svg.text(x, y + 64, colours[i], 12, INK, "middle")
    svg.text(x0 - 60, y + 5, "pin 1 ←", 12, ACC, "end")
    svg.text(x0 - 60, y - 31, "on the display", 11, GREY, "end")
    svg.text(x0 - 60, y + 51, "on the board", 11, GREY, "end")
    svg.text(x0 - 60, y + 69, "wire colour", 11, GREY, "end")
    svg.text(440, 30, "J4, from its square pin 1 at the left-hand end of the board", 12.5, INK, "middle")
    svg.save("a-j4-colours")


def deck_top():
    s, ox, oy = 5.2, 40, 50
    svg = Svg(1120, int(oy + 85 * s + 50))

    def p(x, y):
        return box_page(x, y, ox, oy, s)

    x0, y0 = p(-60, 37.5)
    svg.rect(x0, y0, 120 * s, 75 * s, GREY, 1.2, r=4.2 * s)
    # the lever block, under the flap, dashed
    bx, by = p(28.1, 25.6)
    svg.rect(bx, by, 14.8 * s, 40 * s, GREY, 1.2, dash="5 4")
    # the display, on its nubs
    dx, dy = p(-59, -6)
    svg.rect(dx, dy, 72 * s, 30 * s, INK, 1.8, fill=WHITE, r=1.5 * s)
    ax, ay = p(-23 - 24.3, -21 + 11.9)
    svg.rect(ax, ay, 48.6 * s, 23.7 * s, GREY, 1, fill=GREY_FILL)
    for hx in (-1, 1):
        for hy in (-1, 1):
            nx, ny = p(-23 + hx * 33.2, -21 + hy * 12.2)
            svg.circle(nx, ny, 1.5 * s, INK, 1.4, fill=WHITE)
    # the antenna's coil, round its wall, with dots of adhesive
    cx, cy = p(-34 - 23.1, 15.8 + 17.5)
    svg.rect(cx, cy, 46.2 * s, 35 * s, INK, 2, r=3 * s)
    svg.rect(cx + 4 * s, cy + 4 * s, 38.2 * s, 27 * s, INK, 1.2, r=2 * s)
    for gx, gy in ((-34, 31.3), (-34, 0.3), (-55, 15.8), (-13, 15.8)):
        px, py = p(gx, gy)
        svg.circle(px, py, 2.3 * s * 0.6, ACC, 1, fill=ACC)
    for y in (23.5, 28.5):
        lx0, ly = p(-33.7, y)
        lx1, _ = p(-24.2, y)
        svg.line(lx0, ly, lx1, ly, INK, 3)
    # the hinge and the flap
    hx0, hy0 = p(17.3, 15.6)
    _, hy1 = p(17.3, -16.6)
    fx1, _ = p(43.7, 0)
    _, fy0 = p(0, 27.5)
    _, fy1 = p(0, -16.6)
    svg.rect(hx0, fy0, fx1 - hx0, fy1 - fy0, INK, 1.6, fill="none")
    svg.line(hx0, hy0, hx0, hy1, INK, 4)
    for i in range(9):
        ky0 = hy0 + i * 3.6 * s
        svg.line(hx0 - 5, ky0 + 1, hx0 + 5, ky0 + 1, WHITE, 2)
    R = x0 + 120 * s + 30
    px, py = p(-34, 31.3)
    svg.leader(px, py, R, oy + 20, "Antenna: a few dots of adhesive on its coil", ACC, 13)
    px, py = p(-25, 28.5)
    svg.leader(px, py, R, oy + 62, "Light pipes, dropped into their slots", INK, 13)
    px, py = p(30, 20)
    svg.leader(px, py, R, oy + 140, "Flap, over the lever block (dashed)", INK, 13)
    px, py = p(17.3, 0)
    svg.leader(px, py, R, oy + 182, "Hinge", INK, 13)
    nx, ny = p(10.2, -8.8)
    svg.leader(
        nx, ny, R, oy + 300, "Display: its four holes over the nubs.\nNo adhesive: it's held by the nubs", INK, 13
    )
    svg.text(x0 + 60 * s, y0 + 75 * s + 32, "FRONT", 12, GREY, "middle")
    svg.text(x0 + 60 * s, y0 - 16, "Looking down into the box, the deck in place", 12.5, INK, "middle")
    svg.save("a-deck-top")


def location():
    svg = Svg(900, 440)
    # a machine on a stand: body, work area, controls
    svg.rect(250, 300, 300, 110, INK, 1.6, fill=WHITE)
    svg.text(400, 362, "stand", 12, GREY, "middle")
    svg.rect(270, 120, 260, 180, INK, 1.8, fill=WHITE)
    svg.rect(300, 150, 150, 110, GREY, 1.2, fill=GREY_FILL)
    svg.text(375, 210, "work area:\nswarf, coolant, dust", 11.5, GREY, "middle")
    svg.rect(470, 150, 40, 60, INK, 1.4)
    svg.circle(490, 170, 8, INK, 1.2)
    svg.text(490, 228, "controls", 11, GREY, "middle")
    svg.line(150, 410, 750, 410, GREY, 1.4)
    # good places
    svg.rect(560, 150, 50, 34, ACC, 2.2, fill=ACC_FILL, r=4)
    svg.tick(585, 135)
    svg.text(625, 160, "beside the controls, at hand\nheight, on a rigid panel", 12.5, ACC)
    svg.rect(140, 100, 50, 34, ACC, 2.2, fill=ACC_FILL, r=4)
    svg.tick(165, 85)
    svg.text(130, 160, "or on the wall or bench\nbeside the operator", 12.5, ACC, "middle")
    # bad places
    svg.rect(330, 170, 40, 28, INK, 1.4, dash="4 3")
    svg.tick(350, 160, False)
    svg.rect(270, 350, 40, 28, INK, 1.4, dash="4 3")
    svg.tick(240, 364, False)
    svg.text(
        130, 300, "not in the work area,\nnor low down by the floor,\nnor on anything that moves", 12.5, INK, "middle"
    )
    svg.save("i-location")


def mounting():
    s, ox, oy = 4.4, 60, 60
    svg = Svg(1060, int(oy + 85 * s + 70))

    def p(x, y):
        return box_page(x, y, ox, oy, s)

    x0, y0 = p(-65, 42.5)
    for side in (-1, 1):
        lx, ly = p(side * 74.5 - 9.5 if side > 0 else -74.5, 9.5)
        lx = p(65, 0)[0] if side > 0 else p(-74.5, 0)[0]
        svg.rect(lx, ly, 9.5 * s, 19 * s, INK, 1.6, fill=WHITE, r=2)
        sx, sy = p(side * 68.5, 0)
        svg.rect(sx - 2.5 * s, sy - 4 * s, 5 * s, 8 * s, ACC, 2, fill=WHITE, r=2.5 * s)
        svg.circle(sx, sy, 2.2 * s, ACC, 1.6, fill=ACC_FILL)
    svg.rect(x0, y0, 130 * s, 85 * s, INK, 2, fill=WHITE, r=7.5 * s)
    svg.text(x0 + 65 * s, y0 + 42.5 * s, "box (lid off), from above", 12, GREY, "middle")
    rx, _ = p(74.5, 0)
    sx, sy = p(68.5, 0)
    svg.leader(
        sx, sy, rx + 40, sy - 60, "a screw through each lug's slot:\nNo. 8 or M4 pan head, with a washer", ACC, 12.5
    )
    svg.text(x0 + 65 * s, y0 + 85 * s + 34, "the slots are 137 mm apart, centre to centre", 12.5, INK, "middle")
    svg.save("i-mounting")


def entries():
    svg = Svg(1060, 380)
    s, z0 = 4.4, 250  # z0: the page y of the box's underside

    def wall(ox, length, positions, title, highlight):
        svg.text(ox + length * s / 2, 60, title, 13, INK, "middle", "bold")
        svg.rect(ox, z0 - 36 * s, length * s, 36 * s, INK, 1.8, fill=WHITE, r=3)
        svg.line(ox, z0 - 28.3 * s, ox + length * s, z0 - 28.3 * s, GREY, 1)
        for pos, d in positions:
            cx = ox + (pos + length / 2) * s
            cy = z0 - 16.25 * s
            c, fill, sw = GREY, "none", 1.2
            if pos in highlight:
                c, fill, sw = ACC, ACC_FILL, 2.2
            svg.circle(cx, cy, d / 2 * s, c, sw, fill)
        return ox

    f = 40
    wall(f, 130, [(-44.8, 17), (-24.5, 20), (0, 20), (24.5, 20), (44.8, 17)], "Front, from the front", (24.5, 44.8))
    e = 40 + 130 * s + 70
    wall(e, 85, [(-20.5, 17), (0, 20), (20.5, 17)], "Right-hand end", (-20.5,))
    gx = f + (24.5 + 65) * s
    svg.leader(gx, z0 - 16.25 * s, gx - 40, z0 + 40, "cable gland: the supply lead", ACC, 12.5, "end")
    mx = f + (44.8 + 65) * s
    svg.leader(mx, z0 - 16.25 * s, mx + 30, z0 + 40, "the machine's cable", ACC, 12.5, "start")
    ex = e + (-20.5 + 42.5) * s
    svg.leader(ex, z0 - 16.25 * s, ex + 20, z0 + 40, "or here", ACC, 12.5, "start")
    px = f + (-24.5 + 65) * s
    svg.leader(px, z0 - 16.25 * s, px - 20, z0 + 40, "sounder (pierced at assembly)", GREY, 12, "end")
    svg.text(e + 85 * s / 2, z0 + 74, "(front on the left)", 11, GREY, "middle")
    svg.text(40, 360, "Leave every other entry sealed.", 12.5, INK)
    svg.save("i-entries")


def gland():
    svg = Svg(880, 330)
    wx = 400
    svg.rect(wx - 6, 40, 12, 110, INK, 1.6, fill=GREY_FILL)
    svg.rect(wx - 6, 210, 12, 80, INK, 1.6, fill=GREY_FILL)
    svg.text(wx, 30, "box wall", 11.5, GREY, "middle")
    # the gland: dome nut and body outside, thread through, locknut inside
    svg.rect(wx - 120, 140, 60, 80, INK, 1.8, fill=WHITE, r=10)
    svg.rect(wx - 60, 130, 54, 100, INK, 1.8, fill=WHITE)
    svg.rect(wx + 6, 150, 70, 60, INK, 1.4, fill=WHITE)
    svg.rect(wx + 6, 126, 18, 108, ACC, 2, fill=ACC_FILL)
    svg.text(wx + 15, 254, "locknut", 11.5, ACC, "middle")
    # the cable through it
    svg.rect(wx - 260, 168, 420, 24, INK, 1.6, fill=WHITE, r=10)
    for i, y in enumerate((172, 180, 188)):
        svg.line(wx + 160, y, wx + 230, y - 20 + i * 20, GREY, 2.5)
    svg.text(wx - 200, 162, "supply lead", 11.5, GREY, "middle")
    svg.leader(wx - 110, 150, wx - 190, 80, "dome nut: tighten until\nit grips the outer sheath", INK, 12, "end")
    # the rib, pared back
    svg.poly([(wx + 6, 40), (wx + 40, 40), (wx + 6, 100)], GREY, 1.2, dash="4 3", closed=True)
    svg.poly([(wx + 6, 40), (wx + 22, 40), (wx + 6, 70)], INK, 1.4, fill=GREY_FILL, closed=True)
    svg.leader(
        wx + 30, 55, wx + 120, 60, "the rib beside the entry: pare it back\n(dashed) so the locknut sits flat", INK, 12
    )
    svg.text(wx - 260, 310, "OUTSIDE", 12, GREY)
    svg.text(wx + 160, 310, "INSIDE: the outer sheath ends 10 mm or so in", 12, GREY)
    svg.save("i-gland")


def membrane():
    svg = Svg(900, 320)
    wx = 520
    svg.rect(wx - 6, 40, 12, 100, INK, 1.6, fill=GREY_FILL)
    svg.rect(wx - 6, 176, 12, 100, INK, 1.6, fill=GREY_FILL)
    svg.path(f"M {wx - 4} 140 Q {wx + 10} 149 {wx + 6} 158", ACC, 2.4)
    svg.path(f"M {wx - 4} 176 Q {wx + 10} 167 {wx + 6} 158", ACC, 2.4)
    svg.rect(140, 148, 470, 20, INK, 1.6, fill=WHITE, r=9)
    for i, y in enumerate((152, 158, 164)):
        svg.line(610, y, 680, y - 18 + i * 18, GREY, 2.5)
    # the clip outside, and the slack between
    svg.rect(200, 140, 24, 36, ACC, 2, fill=ACC_FILL, r=3)
    svg.line(150, 200, 760, 200, GREY, 1.2)
    svg.text(160, 218, "the machine's panel", 11, GREY)
    svg.leader(212, 140, 160, 70, "a clip or P-clip within 100 mm\nof the box takes any pull", ACC, 12, "end")
    svg.leader(wx + 6, 150, wx + 40, 70, "membrane: a small hole, so it\nhugs the sheath. A seal, not a grip", ACC, 12)
    svg.text(370, 140, "no tension here", 12, INK, "middle")
    svg.text(650, 250, "INSIDE: sheath at least 10 mm in", 12, GREY, "middle")
    svg.save("i-membrane")


def cable_prep():
    svg = Svg(880, 250)
    y = 120
    svg.rect(60, y - 18, 320, 36, INK, 1.8, fill=WHITE, r=10)
    svg.text(220, y + 5, "outer sheath", 12, GREY, "middle")
    cores = [("brown (L)", -10, 0), ("blue (N)", 0, 0), ("green/yellow (E)", 10, 20)]
    for name, dy, extra in cores:
        end = 640 + extra
        svg.line(380, y + dy, end, y + dy, INK, 6)
        svg.line(380, y + dy, end, y + dy, WHITE, 3)
        svg.line(end, y + dy, end + 44, y + dy, ACC, 3)
        svg.text(end + 52, y + dy + 4, name, 12, INK)
    svg.dim(380, y - 50, 640, y - 50, "cores: as long as they need to be, no more", INK, -10)
    svg.dim(640, y + 46, 684, y + 46, "11 mm", ACC, 14, 12)
    svg.text(
        560, y + 80, "earth 20 mm longer: if the cable is ever pulled, it's the last to come out", 12, INK, "middle"
    )
    svg.save("i-cable-prep")


def lever_insert():
    svg = Svg(900, 280)
    titles = [
        "1  Lift the lever",
        "2  Push the wire in until its\n    insulation meets the block",
        "3  Close the lever; tug the wire",
    ]
    for i, title in enumerate(titles):
        x0 = 30 + i * 290
        svg.text(x0, 36, title, 12.5, INK)
        y = 180
        svg.rect(x0 + 20, y - 40, 170, 50, INK, 1.8, fill=WHITE, r=6)
        svg.circle(x0 + 34, y - 10, 8, INK, 1.2)
        up = i == 1 or i == 0
        if up:
            svg.line(x0 + 130, y - 40, x0 + 40, y - 120, ACC if i == 0 else INK, 8)
        else:
            svg.line(x0 + 130, y - 42, x0 + 30, y - 46, ACC, 8)
        if i:
            svg.line(x0 - 30, y - 10, x0 + 34, y - 10, ACC, 3)
            svg.rect(x0 - 90, y - 16, 62, 12, INK, 1.6, fill=WHITE, r=4)
        if i == 2:
            svg.arrow(x0 - 40, y + 40, x0 - 90, y + 40, INK, 1.6)
            svg.text(x0 - 30, y + 45, "it stays put", 11, GREY)
    svg.save("i-lever-insert")


def flap_close():
    svg = Svg(880, 340)
    floor = 310
    svg.line(80, floor, 800, floor, GREY, 1.4)
    svg.rect(380, floor - 150, 120, 150, INK, 1.8, fill=WHITE, r=6)
    svg.text(440, floor - 70, "lever\nblock", 12, INK, "middle")
    svg.rect(370, floor - 20, 140, 20, GREY, 1.2, fill=GREY_FILL)
    svg.text(560, floor - 6, "recess in the frame", 11, GREY)
    hx, hy = 230, floor - 170
    svg.circle(hx, hy, 8, INK, 1.6)
    svg.line(hx, hy, hx + 300, hy, GREY, 6, dash="8 5")
    svg.raw(f'<g transform="rotate(-25 {hx} {hy})">')
    svg.rect(hx, hy - 6, 300, 14, ACC, 2, fill=ACC_FILL)
    svg.raw("</g>")
    svg.curved_arrow(hx, hy, 320, -22, -5, ACC, 2)
    svg.text(hx - 20, hy + 4, "hinge", 11, GREY, "end")
    svg.text(600, 80, "close the flap over the block:\nits cup fits round the block's top", 12.5, ACC)
    svg.text(600, 140, "check nothing is under its edge;\nthe lid holds it shut", 12.5, INK)
    svg.save("i-flap")


def lid_check():
    s, ox, oy = 4.4, 60, 60
    svg = Svg(1000, int(oy + 85 * s + 50))

    def p(x, y):
        return box_page(x, y, ox, oy, s)

    x0, y0 = p(-65, 42.5)
    svg.rect(x0, y0, 130 * s, 85 * s, INK, 2, fill=WHITE, r=7.5 * s)
    svg.rect(x0 + 5 * s, y0 + 5 * s, 120 * s, 75 * s, ACC, 3, r=4.2 * s, dash="10 6")
    fx, fy = p(17.3, 27.5)
    svg.rect(fx, fy, 26.4 * s, 44 * s, INK, 1.4, fill=GREY_FILL)
    svg.text(fx + 13 * s, fy + 22 * s, "flap", 11.5, INK, "middle")
    R = x0 + 130 * s + 30
    svg.leader(x0 + 125 * s, y0 + 20 * s, R, y0 + 30, "the rim, all round: no wire across it", ACC, 12.5)
    svg.leader(fx + 13 * s, fy + 8 * s, R, y0 + 90, "the flap: shut, nothing under it", INK, 12.5)
    bx, by = p(40, -25)
    svg.leader(bx, by, R, y0 + 150, "button leads: folded in beside the block", INK, 12.5)
    svg.text(
        x0 + 65 * s,
        y0 + 85 * s + 32,
        "The lid goes on without pressing: if it won't, find out why. Then tighten its screws evenly.",
        12.5,
        INK,
        "middle",
    )
    svg.save("i-lid-check")


def drawings():
    flash_usb()
    solder_joints()
    header_square()
    fuse_bend()
    rdm_side()
    psu_pins()
    wire_prep()
    lever_block("a-lever-block", "b")
    lever_block("i-lever-block", "f")
    crimp()
    button_wiring()
    piezo()
    lens_seal()
    button_lid()
    lid_plan()
    hinge()
    exploded()
    pcb_drop()
    j4_colours()
    deck_top()
    location()
    mounting()
    entries()
    gland()
    membrane()
    cable_prep()
    lever_insert()
    flap_close()
    lid_check()


if __name__ == "__main__":
    drawings()
    board_figures()
