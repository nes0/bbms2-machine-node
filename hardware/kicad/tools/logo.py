"""Put the logo on the front silkscreen, and on the back, bigger, with the board's name under it.

    python3 logo.py IN.kicad_pcb OUT.kicad_pcb [logo.svg]

The logo is read from an SVG's first path (filled, as Inkscape writes it: M/L/H/V/C/S/Q/T/Z, absolute or
relative, inside one translate), flattened, filled even-odd, and drawn as filled polygons on F.SilkS, in a group
called 'logo', and mirrored on B.SilkS, in 'logo back'; the name is a text on B.SilkS in a group called 'name'.
Running it again replaces them all.
"""

import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "..", "reference", "bb-logo-ai-traced-2.svg")
# Where, in the box's coordinates (X = 100 + x, Y = 100 - y): the clear space below the fuse, between the relay
# and J1/J3. And its size: the width of the logo, mm.
LOGO_CENTRE = (15.75, -22.6)
LOGO_SIZE = 9.5
# On the back, under the power supply (no pads there, between its four mounting holes): the logo, and the name
# under it.
BACK_LOGO_CENTRE = (1.7, 4.5)
BACK_LOGO_SIZE = 18
NAME = "RFID machine node"
NAME_CENTRE = (1.7, -8.0)
NAME_SIZE = 2.5

mm = pcbnew.FromMM


def parse_path(d):
    """SVG path data to a list of closed polylines (lists of (x, y))."""
    toks = re.findall(r"[MmLlHhVvCcSsQqTtZzAa]|-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", d)
    i = 0
    cmd = None
    x = y = 0.0
    sx = sy = 0.0
    last_c = None
    paths, cur = [], []

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    def bez(p0, p1, p2, p3, n=12):
        return [
            (
                (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t**3 * p3[0],
                (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t**3 * p3[1],
            )
            for t in [k / n for k in range(1, n + 1)]
        ]

    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if cur:
                    paths.append(cur)
                    cur = []
                x, y = sx, sy
                last_c = None
                continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if c == "M":
            if cur:
                paths.append(cur)
            x, y = ox + num(), oy + num()
            sx, sy = x, y
            cur = [(x, y)]
            cmd = "l" if rel else "L"
            last_c = None
        elif c == "L":
            x, y = ox + num(), oy + num()
            cur.append((x, y))
            last_c = None
        elif c == "H":
            x = ox + num()
            cur.append((x, y))
            last_c = None
        elif c == "V":
            y = oy + num()
            cur.append((x, y))
            last_c = None
        elif c == "C":
            p1 = (ox + num(), oy + num())
            p2 = (ox + num(), oy + num())
            p3 = (ox + num(), oy + num())
            cur += bez((x, y), p1, p2, p3)
            x, y = p3
            last_c = p2
        elif c == "S":
            p1 = (2 * x - last_c[0], 2 * y - last_c[1]) if last_c else (x, y)
            p2 = (ox + num(), oy + num())
            p3 = (ox + num(), oy + num())
            cur += bez((x, y), p1, p2, p3)
            x, y = p3
            last_c = p2
        elif c == "Q":
            q = (ox + num(), oy + num())
            p3 = (ox + num(), oy + num())
            p1 = (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y))
            p2 = (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1]))
            cur += bez((x, y), p1, p2, p3)
            x, y = p3
            last_c = None
        else:
            raise ValueError("path command not handled: " + cmd)
    if cur:
        paths.append(cur)
    return paths


svg = open(SVG).read()
vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
tr = re.search(r"translate\(([-\d.eE]+)[ ,]+([-\d.eE]+)\)", svg)
tx, ty = (float(tr.group(1)), float(tr.group(2))) if tr else (0.0, 0.0)
d = re.search(r'<path[^>]*\sd="([^"]+)"', svg).group(1)
loops = parse_path(d)

b = pcbnew.LoadBoard(sys.argv[1])
for g in list(b.Groups()):
    if g.GetName() in ("logo", "logo back", "name"):
        for it in list(g.GetItems()):
            b.Delete(it)
        b.Delete(g)


def draw(centre, size, layer, mirror, name):
    """The logo, size wide, centred at centre (box coordinates), on layer; mirror: flipped left to right."""
    k = size / vb[2]
    cx, cy = 100 + centre[0], 100 - centre[1]
    shape = pcbnew.SHAPE_POLY_SET()
    for lp in loops:
        if len(lp) < 3:
            continue
        one = pcbnew.SHAPE_POLY_SET()
        one.NewOutline()
        for px, py in lp:
            u = (px + tx - vb[0] - vb[2] / 2) * k
            X = cx - u if mirror else cx + u
            Y = cy + (py + ty - vb[1] - vb[3] / 2) * k
            one.Append(mm(X), mm(Y))
        shape.BooleanXor(one) if hasattr(shape, "BooleanXor") else shape.BooleanAdd(one)
    shape.Fracture()
    group = pcbnew.PCB_GROUP(b)
    group.SetName(name)
    b.Add(group)
    for i in range(shape.OutlineCount()):
        sh = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_POLY)
        one = pcbnew.SHAPE_POLY_SET()
        one.AddOutline(shape.Outline(i))
        sh.SetPolyShape(one)
        sh.SetFilled(True)
        sh.SetWidth(0)
        sh.SetLayer(layer)
        b.Add(sh)
        group.AddItem(sh)
    return shape.OutlineCount()


n = draw(LOGO_CENTRE, LOGO_SIZE, pcbnew.F_SilkS, False, "logo")
draw(BACK_LOGO_CENTRE, BACK_LOGO_SIZE, pcbnew.B_SilkS, True, "logo back")

t = pcbnew.PCB_TEXT(b)
t.SetText(NAME)
t.SetLayer(pcbnew.B_SilkS)
t.SetMirrored(True)
t.SetTextSize(pcbnew.VECTOR2I(mm(NAME_SIZE), mm(NAME_SIZE)))
t.SetTextThickness(mm(NAME_SIZE * 0.15))
t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
t.SetPosition(pcbnew.VECTOR2I(mm(100 + NAME_CENTRE[0]), mm(100 - NAME_CENTRE[1])))
b.Add(t)
g2 = pcbnew.PCB_GROUP(b)
g2.SetName("name")
b.Add(g2)
g2.AddItem(t)
b.Save(sys.argv[2])
print("logo:", len(loops), "loops ->", n, "polygons, front and back; name on the back")
