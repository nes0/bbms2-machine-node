# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "scikit-image"]
# ///
"""Draw the assembly guide's 3D views from the OpenSCAD models, as line drawings, into img/.

    uv run hardware/assembly/projections.py

Each part is exported from ../openscad/ as a mesh (with openscad-nightly, or $OPENSCAD), cached in
../openscad/out/meshes/ until a .scad file changes. Then, for each view:

1. every part's triangles are drawn into a depth buffer, which also records which part is nearest at each pixel;
2. the edges worth drawing are found: creases (where the faces either side meet at more than CREASE degrees),
   outlines (where a face towards the viewer meets one facing away) and open edges;
3. each edge is tested against the depth buffer along its length, and only the parts of it that nothing is in
   front of are drawn, as SVG lines;
4. the highlighted parts are given a pale fill, traced from the depth buffer's record of which part is where.

So the drawings are vectors, in the same style as figures.py's: black lines, grey for context, and the highlight
colour for what the step is about.
"""

import glob
import hashlib
import math
import os
import subprocess

import numpy as np
from figures import ACC, ACC_FILL, GREY, INK, Svg
from skimage.measure import approximate_polygon, find_contours

HERE = os.path.dirname(os.path.abspath(__file__))
SCAD = os.path.join(HERE, "..", "openscad")
MESHES = os.path.join(SCAD, "out", "meshes")
OPENSCAD = os.environ.get("OPENSCAD", "openscad-nightly")

PCB_Z = 11.9  # the board's underside (layout.scad's pcb_z): pcb_dummy.scad draws it from z = 0
CREASE = 28  # degrees between faces' normals for their shared edge to be drawn
SCALE = 4.4  # page px per mm
OVERSAMPLE = 3  # the depth buffer's pixels per page px

PARTS = {  # name: what to put in a .scad file in out/meshes/ to draw it, in the box's coordinates
    "box": "use <../../junction_box.scad>\njunction_box_base();",
    "lower": "use <../../skeleton.scad>\nlower();",
    "deck": "use <../../skeleton.scad>\ndeck();",
    "flap": "use <../../skeleton.scad>\nflap();",
    "piezo": "use <../../skeleton.scad>\npiezo_disc();",
    "esp32": "use <../../layout.scad>\nesp32();",
    "psu": "use <../../layout.scad>\npsu();",
    "relay": "use <../../layout.scad>\nrelay();",
    "ct": "use <../../layout.scad>\nct();",
    "rdm": "use <../../layout.scad>\nrdm();",
    "lever": "use <../../layout.scad>\nlever();",
    "antenna": "use <../../layout.scad>\nantenna();",
    "display": "use <../../layout.scad>\ndisplay();",
    "pipes": "use <../../layout.scad>\nlight_pipes();",
    "pcb": None,  # pcb_dummy.scad itself, lifted to PCB_Z
}


# ---- Meshes -----------------------------------------------------------------------------------------------------


def export(name):
    """The part's mesh file, exported again if any .scad file has changed since."""
    os.makedirs(MESHES, exist_ok=True)
    h = hashlib.sha1()
    for f in sorted(glob.glob(os.path.join(SCAD, "*.scad"))):
        with open(f, "rb") as fh:
            h.update(fh.read())
    src = PARTS[name]
    h.update((src or "pcb").encode())
    stl = os.path.join(MESHES, f"{name}-{h.hexdigest()[:12]}.stl")
    if not os.path.exists(stl):
        if src is None:
            scad = os.path.join(SCAD, "pcb_dummy.scad")
        else:
            scad = os.path.join(MESHES, f"_{name}.scad")
            with open(scad, "w") as f:
                f.write(src + "\n")
        print("exporting", name)
        subprocess.run(
            [OPENSCAD, "--backend=manifold", "--export-format", "binstl", "-o", stl, scad],
            check=True, capture_output=True,
        )  # fmt: skip
    return stl


class Mesh:
    def __init__(self, path, offset=(0, 0, 0)):
        with open(path, "rb") as f:
            data = f.read()
        n = int.from_bytes(data[80:84], "little")
        rec = np.frombuffer(
            data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84
        )
        tri = rec["v"].astype(float).reshape(-1, 3) + np.asarray(offset, float)
        verts, inverse = np.unique(np.round(tri, 4), axis=0, return_inverse=True)
        faces = inverse.reshape(-1, 3)
        a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
        normals = np.cross(b - a, c - a)
        length = np.linalg.norm(normals, axis=1)
        keep = length > 1e-9
        self.verts, self.faces, self.normals = verts, faces[keep], normals[keep] / length[keep, None]
        self._edges()

    def _edges(self):
        f = self.faces
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        owner = np.tile(np.arange(len(f)), 3)
        e.sort(axis=1)
        uniq, inv, counts = np.unique(e, axis=0, return_inverse=True, return_counts=True)
        order = np.argsort(inv, kind="stable")
        starts = np.concatenate([[0], np.cumsum(counts)[:-1]])
        two = counts == 2
        f1 = owner[order[starts[two]]]
        f2 = owner[order[starts[two] + 1]]
        cosang = np.einsum("ij,ij->i", self.normals[f1], self.normals[f2])
        crease = cosang < math.cos(math.radians(CREASE))
        self.fixed = np.concatenate([uniq[two][crease], uniq[counts != 2]])  # creases, and open or odd edges
        self.smooth = uniq[two][~crease]  # drawn only where they're an outline
        self.smooth_faces = np.stack([f1[~crease], f2[~crease]], axis=1)


_cache = {}


def mesh(name, offset=(0, 0, 0)):
    key = (name, tuple(offset))
    if key not in _cache:
        off = np.asarray(offset, float) + (np.array([0, 0, PCB_Z]) if name == "pcb" else 0)
        _cache[key] = Mesh(export(name), off)
    return _cache[key]


# ---- Views --------------------------------------------------------------------------------------------------------


class View:
    """An orthographic view from the direction `eye` (towards the viewer), the box's z up the page."""

    def __init__(self, eye):
        c = np.asarray(eye, float)
        self.v = -c / np.linalg.norm(c)  # the direction we look in
        right = np.cross(self.v, [0, 0, 1])
        self.right = right / np.linalg.norm(right)
        self.up = np.cross(self.right, self.v)

    def project(self, p):
        p = np.asarray(p, float)
        return np.stack([p @ self.right, -(p @ self.up), p @ self.v], axis=-1)


FRONT = View((0.45, -1.0, 0.8))  # from the front, a little right, above
BACK = View((-0.45, 1.0, 0.85))  # from the back, a little left, above
BELOW = View((-0.5, 0.9, -0.75))  # from the back left, below


class Scene:
    """Parts: (name, offset, style), style 'hl' (the step), 'ink', or 'grey' (for context).
    Wires: (3D points, style), drawn as thick lines where they can be seen."""

    def __init__(self, view, parts, wires=()):
        self.view = view
        self.parts = [(mesh(n, off), style) for n, off, style in parts]
        self.wires = list(wires)
        pts = np.concatenate(
            [view.project(m.verts) for m, _ in self.parts] + [view.project(np.asarray(w, float)) for w, _ in self.wires]
        )
        self.lo, self.hi = pts.min(axis=0), pts.max(axis=0)

    # page coordinates
    def page(self, p, ox, oy):
        q = self.view.project(p)
        return (q[..., 0] - self.lo[0]) * SCALE + ox, (q[..., 1] - self.lo[1]) * SCALE + oy

    def size(self):
        return (self.hi[0] - self.lo[0]) * SCALE, (self.hi[1] - self.lo[1]) * SCALE

    def render(self, svg, ox, oy):
        k = SCALE * OVERSAMPLE
        w, h = (int((self.hi[i] - self.lo[i]) * k) + 4 for i in (0, 1))
        zbuf = np.full((h, w), np.inf)
        idbuf = np.full((h, w), -1, dtype=np.int32)
        projected = []
        for i, (m, _) in enumerate(self.parts):
            q = self.view.project(m.verts)
            r = np.stack([(q[:, 0] - self.lo[0]) * k + 2, (q[:, 1] - self.lo[1]) * k + 2, q[:, 2]], axis=1)
            projected.append(r)
            rasterise(r[m.faces], i, zbuf, idbuf)
        # pale fills for the highlighted parts, traced from which part is nearest at each pixel
        hl = [i for i, (_, s) in enumerate(self.parts) if s == "hl"]
        if hl:
            mask = np.isin(idbuf, hl).astype(float)
            d = []
            for c in find_contours(np.pad(mask, 1), 0.5):
                c = approximate_polygon(c, 0.8)
                if len(c) < 3:
                    continue
                pts = [
                    (ox + (x - 3) / OVERSAMPLE, oy + (y - 3) / OVERSAMPLE) for y, x in c
                ]  # (the pad, and the 2 px margin)
                d.append("M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z")
            svg.raw(f'<path d="{" ".join(d)}" fill="{ACC_FILL}" fill-rule="evenodd" stroke="none"/>')
        near = local_max(zbuf)
        styles = {"hl": (ACC, 1.5), "ink": (INK, 1.0), "grey": (GREY, 0.8)}
        for (m, style), r in zip(self.parts, projected, strict=True):
            # outlines: smooth edges between a face towards us and one away
            facing = (m.normals @ self.view.v) < 0
            sil = facing[m.smooth_faces[:, 0]] != facing[m.smooth_faces[:, 1]]
            edges = np.concatenate([m.fixed, m.smooth[sil]])
            c, lw = styles[style]
            segments = visible(r[edges[:, 0]], r[edges[:, 1]], near, 0.35)
            emit(svg, segments, c, lw, ox, oy)
        for pts, style in self.wires:
            q = self.view.project(np.asarray(pts, float))
            r = np.stack([(q[:, 0] - self.lo[0]) * k + 2, (q[:, 1] - self.lo[1]) * k + 2, q[:, 2]], axis=1)
            segments = visible(r[:-1], r[1:], near, 1.5)
            c, lw = (ACC, 3.0) if style == "hl" else (INK, 2.0)
            emit(svg, segments, c, lw, ox, oy)


def rasterise(tris, ident, zbuf, idbuf):
    """Draw triangles (n, 3, [x, y, depth]) into the depth buffer, nearest wins."""
    h, w = zbuf.shape
    x0 = np.clip(np.floor(tris[:, :, 0].min(axis=1)).astype(int), 0, w - 1)
    x1 = np.clip(np.ceil(tris[:, :, 0].max(axis=1)).astype(int), 0, w - 1)
    y0 = np.clip(np.floor(tris[:, :, 1].min(axis=1)).astype(int), 0, h - 1)
    y1 = np.clip(np.ceil(tris[:, :, 1].max(axis=1)).astype(int), 0, h - 1)
    for t, a, b, c, d in zip(tris, x0, x1, y0, y1, strict=True):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-9:
            continue
        xs, ys = np.meshgrid(np.arange(a, b + 1) + 0.5, np.arange(c, d + 1) + 0.5)
        w0 = ((bx - xs) * (cy - ys) - (by - ys) * (cx - xs)) / area
        w1 = ((cx - xs) * (ay - ys) - (cy - ys) * (ax - xs)) / area
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        z = w0 * az + w1 * bz + w2 * cz
        region = zbuf[c : d + 1, a : b + 1]
        nearer = inside & (z < region)
        region[nearer] = z[nearer]
        idbuf[c : d + 1, a : b + 1][nearer] = ident


def local_max(z):
    """Each pixel's farthest depth among itself and its eight neighbours: an edge at a part's outline is then
    tested against what's beside it, not just the part it bounds."""
    p = np.pad(z, 1, constant_values=np.inf)
    stack = [p[1 + dy : p.shape[0] - 1 + dy, 1 + dx : p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    return np.max(stack, axis=0)


def visible(a, b, near, eps):
    """The parts of the edges a-b (raster x, y, depth) that nothing is in front of, as raster segments."""
    h, w = near.shape
    length = np.hypot(b[:, 0] - a[:, 0], b[:, 1] - a[:, 1])
    n = np.maximum(2, np.ceil(length / 0.7).astype(int) + 1)
    idx = np.repeat(np.arange(len(a)), n)
    t = np.concatenate([np.linspace(0, 1, k) for k in n])
    p = a[idx] + (b[idx] - a[idx]) * t[:, None]
    px = np.clip(p[:, 0].astype(int), 0, w - 1)
    py = np.clip(p[:, 1].astype(int), 0, h - 1)
    ok = p[:, 2] <= near[py, px] + eps
    segments = []
    start = np.concatenate([[0], np.cumsum(n)[:-1]])
    for e, s in enumerate(start):
        run = ok[s : s + n[e]]
        if not run.any():
            continue
        pts = p[s : s + n[e]]
        edges = np.flatnonzero(np.diff(np.concatenate([[0], run.astype(int), [0]])))
        for i in range(0, len(edges), 2):
            i0, i1 = edges[i], edges[i + 1] - 1
            if i1 > i0:
                segments.append((pts[i0, :2], pts[i1, :2]))
    return segments


def emit(svg, segments, colour, width, ox, oy):
    d = []
    for (x0, y0), (x1, y1) in segments:
        x0, x1 = (ox + (v - 2) / OVERSAMPLE for v in (x0, x1))
        y0, y1 = (oy + (v - 2) / OVERSAMPLE for v in (y0, y1))
        if math.hypot(x1 - x0, y1 - y0) < 0.6:
            continue
        d.append(f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}")
    if d:
        svg.raw(
            f'<path d="{"".join(d)}" stroke="{colour}" stroke-width="{width}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )


# ---- The steps ------------------------------------------------------------------------------------------------------

BOARD = ["pcb", "psu", "relay", "ct", "rdm"]  # what's soldered to the board
FRAME = ["lower", "piezo"]
DECK = ["deck", "flap", "display"]


def parts(names, style, offset=(0, 0, 0)):
    return [(n, offset, style) for n in names]


def bbox(name, offset=(0, 0, 0)):
    m = mesh(name, offset)
    return m.verts.min(axis=0), m.verts.max(axis=0)


def figure(name, scene, notes=(), arrows=(), width=None):
    """notes: [(3D point, text)] labelled on the right; arrows: [(3D from, 3D to)] in the highlight colour."""
    sw, sh = scene.size()
    ox, oy, right = 30, 40, 330
    svg = Svg(int(width or sw + ox + right), int(sh + oy + 40))
    scene.render(svg, ox, oy)
    for a, b in arrows:
        (x0, y0), (x1, y1) = (scene.page(p, ox, oy) for p in (a, b))
        svg.arrow(float(x0), float(y0), float(x1), float(y1), ACC, 2.4, 11)
    tx = ox + sw + 40
    rows = sorted(((scene.page(p, ox, oy), text, hl) for p, text, hl in notes), key=lambda r: r[0][1])
    last = -1e9
    for (px, py), text, hl in rows:
        y = max(float(py), last + 20 + 15 * text.count("\n"))
        last = y + 15 * text.count("\n")
        svg.leader(float(px), float(py), tx, y, text, ACC if hl else INK, 13)
    svg.save(name)


def j_pins(ref):
    """A header's pins' tops, in the box's coordinates (KiCad's x - 100, 100 - y; 8.5 above the board's top)."""
    z = PCB_Z + 1.6 + 8.5
    rows = {"J4": (46, 122, 8), "J5": (46, 127, 2), "J6": (52.5, 127, 2), "J7": (59, 127, 2)}
    x, y, n = rows[ref]
    return [np.array([x + 2.54 * i - 100, 100 - y, z]) for i in range(n)]


def curve(a, b, sag=0.0, lift=0.0, n=24):
    """A wire from a to b: a smooth curve that rises by `lift` from each end, and sags by `sag` in the middle."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    c1 = a + np.array([0, 0, lift])
    c2 = b + np.array([0, 0, lift])
    t = np.linspace(0, 1, n)[:, None]
    p = (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t**2 * c2 + t**3 * b
    p[:, 2] -= sag * np.sin(np.pi * t[:, 0])
    return p


def step1():
    lift = (0, 30, 12)
    lo, hi = bbox("piezo")
    c = (lo + hi) / 2
    scene = Scene(BACK, parts(["lower"], "ink") + parts(["piezo"], "hl", lift))
    figure(
        "p1-sounder",
        scene,
        notes=[
            (c + lift, "the sounder: glue it by its rim into\nthe recess in the frame's front wall", True),
            (c + (0, 0, -9), "its recess, facing the box's\nfront entry second from the left", False),
        ],
        arrows=[(c + np.array(lift) + (0, -8, 0), c + (0, 6, 2))],
    )


def step2():
    lift = (0, 0, 32)
    block = (34, -6, 30)
    lo, hi = bbox("lever", block)
    wires = []
    pads = {"J1": (24.5, -19), "J3": (24.5, -26), "J2": (24.5, 18.5), "J8": (9.4, 16.95)}
    top = PCB_Z + 1.6
    ends = {
        "J1": (lo[0] + 3, lo[1], lo[2] + 4.6),
        "J3": (lo[0] + 3, lo[1], lo[2] + 9.6),
        "J2": (lo[0] + 3, hi[1], lo[2] + 19.6),
        "J8": (lo[0] + 3, hi[1], lo[2] + 24.6),
    }
    for ref, (x, y) in pads.items():
        a = np.array([x, y, top]) + lift
        wires.append((curve(a, ends[ref], sag=4, lift=12), "hl"))
    scene = Scene(FRONT, parts(FRAME, "ink") + parts(BOARD, "hl", lift) + parts(["lever"], "hl", block), wires)
    figure(
        "p2-board",
        scene,
        notes=[
            (
                (-40, -29, PCB_Z + 32),
                "the board: front edge in under the lip,\nthen press the back down past the clips",
                True,
            ),
            ((lo + hi) / 2, "the lever block hangs on its wires;\npress it into its recess once the board's in", True),
            ((-24.5, -36, 18), "the sounder, glued in", False),
        ],
        arrows=[((-40, -10, PCB_Z + 26), (-40, -10, PCB_Z + 6)), ((10, -10, PCB_Z + 26), (10, -10, PCB_Z + 6))],
    )


def step3():
    lift = (0, 0, 26)
    lo, hi = bbox("piezo")
    piezo_top = np.array([(lo[0] + hi[0]) / 2, hi[1], hi[2] - 1])
    wires = [(curve(piezo_top, j_pins("J7")[0], lift=6), "hl")]
    for ref, dx in (("J5", 0), ("J6", 6)):
        p = j_pins(ref)[0]
        wires.append((curve(p, p + np.array([10 + dx, -6, 42]), lift=16), "hl"))
    scene = Scene(FRONT, parts(FRAME + BOARD + ["lever"], "ink") + parts(["esp32"], "hl", lift), wires)
    lo_e, hi_e = bbox("esp32", lift)
    figure(
        "p3-plugs",
        scene,
        notes=[
            ((lo_e + hi_e) / 2, "the ESP32: antenna end to the back;\nevery pin in a socket", True),
            (j_pins("J7")[0], "J7: the sounder", True),
            (j_pins("J5")[0] + (10, -6, 42), "J5: Stop (red), J6: Fault (blue),\nfrom the buttons in the lid", True),
        ],
        arrows=[((-41.75, 9.4, PCB_Z + 30), (-41.75, 9.4, PCB_Z + 13))],
    )


def step4():
    lift = (0, 0, 18)
    scene = Scene(FRONT, parts(["deck", "flap"], "ink") + parts(["display"], "hl", lift))
    lo, hi = bbox("display", lift)
    figure(
        "p4-display",
        scene,
        notes=[
            ((lo + hi) / 2, "the display, glass up: its corner holes\nover the four nubs. No glue", True),
            ((17.3, 0, 33), "the flap's hinge", False),
        ],
        arrows=[((-23, -21, 52), (-23, -21, 38))],
    )


def step5():
    lift = (0, 0, 40)
    lo, hi = bbox("display", lift)
    wires = []
    pins = j_pins("J4")
    for i, p in enumerate(pins):
        a = np.array([-39 + 0.6 * i, -27 + 1.6 * i, lo[2]])
        wires.append((curve(a, p, sag=0, lift=-8, n=20), "hl"))
    scene = Scene(FRONT, parts(FRAME + BOARD + ["lever", "esp32"], "ink") + parts(DECK, "grey", lift), wires)
    figure(
        "p5-display-plugs",
        scene,
        notes=[
            (pins[0], "the display's eight wires onto J4,\nby colour (printed beside the pins)", True),
            ((lo + hi) / 2, "the deck, held above, display in it", False),
        ],
    )


def step6():
    lift = (0, 0, 28)
    scene = Scene(
        FRONT,
        parts(FRAME + BOARD + ["lever", "esp32"], "ink") + parts(DECK, "hl", lift) + parts(["pipes"], "hl", (0, 0, 48)),
    )
    lo, hi = bbox("deck", lift)
    figure(
        "p6-deck",
        scene,
        notes=[
            ((lo + hi) / 2 + (8, 0, 0), "the deck: press it down evenly onto\nits six pegs, the flap open", True),
            ((-28, 26, 70), "then the light pipes into their slots", True),
            ((35, 5, 22), "the lever block, in its recess", False),
        ],
        arrows=[((-50, -30, 62), (-50, -30, 36)), ((10, 30, 62), (10, 30, 36))],
    )


def step7():
    lift = (0, 0, 16)
    lo, hi = bbox("antenna", lift)
    lead = [(-34, hi[1], lo[2] + 1), (-34, hi[1] + 1.5, lo[2] - 3), (-34, 35.6, lo[2] - 14), (-34, 35.6, 10)]
    scene = Scene(
        BACK,
        parts(FRAME + BOARD + ["lever", "esp32"] + DECK + ["pipes"], "ink") + parts(["antenna"], "hl", lift),
        [(np.array(lead), "hl")],
    )
    figure(
        "p7-antenna",
        scene,
        notes=[
            (
                (lo + hi) / 2 + (-23, 0, 0),
                "the antenna's coil over its wall, its lead at the\nback; a few dots of adhesive on the coil",
                True,
            ),
            ((-34, 35.6, 14), "the lead drops down behind the frame", True),
        ],
        arrows=[((-34, 15.8, 52), (-34, 15.8, 37))],
    )


def step8():
    lo, hi = bbox("rdm")
    plug = np.array([-34.7, -5.5, PCB_Z - 4])
    floor = 4.5
    lead = [
        (-34, 35.6, 30), (-34, 35.6, floor + 1), (-34, 30, floor + 0.8), (-34.5, 10, floor + 0.8),
        (-34.7, 0, floor + 0.8), plug + (0, 0, -4), plug,
    ]  # fmt: skip
    scene = Scene(
        BELOW,
        parts(["lower", "piezo"] + BOARD + ["lever", "esp32"] + DECK, "ink"),
        [(np.array(lead, float), "hl")],
    )
    figure(
        "p8-antenna-lead",
        scene,
        notes=[
            ((-34, 35.6, 20), "down behind the frame, between\nthe back wall's two left-hand bosses", True),
            ((-34.3, 20, floor), "through the slot in the frame's ring,\nthen along the channel, pulled tight", True),
            (
                plug,
                "push the plug up onto P2, through the\nboard's cut-out; tuck the spare lead\n"
                "between the board and the frame's rails",
                True,
            ),
        ],
    )


def step9():
    lift = (0, 0, 46)
    inside = FRAME + BOARD + ["lever", "esp32"] + DECK + ["pipes", "antenna"]
    scene = Scene(FRONT, parts(["box"], "grey") + parts(inside, "ink", lift))
    figure(
        "p9-into-box",
        scene,
        notes=[
            (
                (-40, -30, 46 + 20),
                "lower it straight in, the lever block's end\nto the right; it's held by its fit at the corners",
                True,
            ),
            ((-58, 34, 46 + 4), "nothing hanging below: a loose antenna\nlead stops it going all the way down", False),
        ],
        arrows=[((-62, -20, 90), (-62, -20, 60)), ((62, 20, 90), (62, 20, 60))],
    )


if __name__ == "__main__":
    step1()
    step2()
    step3()
    step4()
    step5()
    step6()
    step7()
    step8()
    step9()
