"""Write the board's holes and parts for OpenSCAD: every through-hole pad (whose solder and lead tails are under the
board) and every bare hole, in the box's coordinates (x = X - 100, y = 100 - Y), for skeleton.scad, which has to
keep clear of the tails and locate on the holes; and every footprint's courtyard, for pcb_dummy.scad.

    python3 export_scad.py [machine-node.kicad_pcb] [../../openscad/pcb_holes.scad]
"""

import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "machine-node.kicad_pcb")
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "..", "openscad", "pcb_holes.scad")
b = pcbnew.LoadBoard(src)
MM = pcbnew.ToMM
tht, npth, parts = [], [], []
for p in b.GetPads():
    x, y = MM(p.GetPosition().x) - 100, 100 - MM(p.GetPosition().y)
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        npth.append((x, y, MM(p.GetDrillSize().x)))
    elif p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        s = p.GetSize(pcbnew.F_Cu) if hasattr(p, "GetSize") else p.GetSize()
        tht.append((p.GetParentFootprint().GetReference(), x, y, max(MM(s.x), MM(s.y)), MM(p.GetDrillSize().x)))
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    side = "B" if fp.IsFlipped() else "F"
    cy = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
    parts.append(
        (
            fp.GetReference(),
            fp.GetFPID().GetLibItemName().wx_str(),
            side,
            MM(bb.GetLeft()) - 100,
            MM(bb.GetRight()) - 100,
            100 - MM(bb.GetBottom()),
            100 - MM(bb.GetTop()),
            fp.GetOrientationDegrees(),
        )
    )
with open(dst, "w") as f:
    f.write("// Made by hardware/kicad/tools/export_scad.py from the KiCad board: do not edit; run it again.\n")
    f.write(
        "// Through-hole pads: [ref, x, y, pad size, drill]; under the board, each has a solder fillet"
        " and a lead tail.\n"
    )
    f.write(
        "function pcb_tht() = [\n"
        + ",\n".join(f'    ["{r}", {x:.3f}, {y:.3f}, {d:.2f}, {h:.2f}]' for r, x, y, d, h in tht)
        + "\n];\n"
    )
    f.write("// Bare holes: [x, y, diameter].\n")
    f.write("function pcb_npth() = [\n" + ",\n".join(f"    [{x:.3f}, {y:.3f}, {d:.2f}]" for x, y, d in npth) + "\n];\n")
    f.write("// Footprints: [ref, footprint, side, x from, x to, y from, y to, rotation]: the courtyard's extent.\n")
    f.write(
        "function pcb_parts() = [\n"
        + ",\n".join(
            f'    ["{r}", "{n}", "{s}", {x0:.2f}, {x1:.2f}, {y0:.2f}, {y1:.2f}, {a:.0f}]'
            for r, n, s, x0, x1, y0, y1, a in parts
        )
        + "\n];\n"
    )
print(len(tht), "through-hole pads,", len(npth), "holes,", len(parts), "footprints ->", dst)
