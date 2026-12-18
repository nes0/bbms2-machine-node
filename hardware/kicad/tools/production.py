"""Make the files to order the board from JLCPCB, made and assembled, in ../production/ (not checked in):

    machine-node-gerbers.zip   Gerbers and drill files, for the board
    machine-node-bom.csv       JLCPCB's BOM: the parts it fits (those with an LCSC number), grouped
    machine-node-cpl.csv       JLCPCB's placement (CPL) file, for the same parts
    machine-node-hand.csv      everything else, to fit by hand: the through-hole parts, and what the modules
                               stand on (the ESP32's sockets, the power supply's single pins)

It checks the board first (DRC errors and the schematic's parity): it stops if there are any. Run it on the saved
board (KiCad's open copy isn't seen until it's saved).

    python3 production.py [machine-node.kicad_pcb]

Rotations go to JLCPCB as KiCad has them, but for ROTATE's corrections (Q1 and U3). Check the placement
preview on JLCPCB's site before ordering, the polarised parts above all (D1, D2, D4, Q1, U3).
"""

import csv
import glob
import os
import re
import subprocess
import sys
import zipfile
from collections import OrderedDict

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD = os.path.join(HERE, "..")
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KICAD, "machine-node.kicad_pcb")
OUT = os.path.join(KICAD, "production")
NAME = "machine-node"

LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"

# [footprint name pattern, degrees to add, anticlockwise as JLCPCB counts them]: where JLCPCB's part is drawn
# turned from KiCad's footprint. From JLCPCB's preview (2026-12-16): Q1 was 180° out, and U3 needed turning 90°
# clockwise. The diodes and LEDs were right as they were: the preview's "+" is on the anode, as on the board.
ROTATE = [("^SOT-23", 180), ("^SOIC-", 270)]

# What the parts on the board stand on or plug into, that the schematic has no symbol for: ref -> [(qty, part)]
EXTRAS = {
    "U1": [(2, "Female socket, 1x15, 2.54 mm, straight, 8.5 mm high (the ESP32 board plugs in on its own pins)")],
    "PS1": [
        (
            4,
            "Pin header, 1x1, 2.54 mm, straight, 2.5 mm plastic (cut from a strip): the power supply stands on "
            "them, soldered into both boards",
        )
    ],
    "U2": [(0, "none: soldered in on its own pin headers, their plastic on the board")],
}


def run(*args):
    print("$", " ".join(args))
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.stdout.write(r.stdout + r.stderr)
        sys.exit(f"failed: {args[0]} {args[1]} {args[2]}")
    return r.stdout


def natural(ref):
    m = re.match(r"([A-Za-z]+)(\d+)", ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


def rotation(name, rot):
    for pat, add in ROTATE:
        if re.search(pat, name):
            rot += add
    return (rot + 360) % 360


os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*")):
    os.remove(f)

# 1. Checks: no DRC errors, and the board matches the schematic.
rpt = os.path.join(OUT, "drc.rpt")
run("kicad-cli", "pcb", "drc", "--schematic-parity", "--severity-error", "--exit-code-violations", "-o", rpt, SRC)
os.remove(rpt)

# 2. Gerbers and drill files (JLCPCB's settings: Protel extensions, separate PTH and NPTH files in mm, oval holes
#    in the alternate drill mode), zipped.
gerb = os.path.join(OUT, "gerbers")
os.makedirs(gerb)
run("kicad-cli", "pcb", "export", "gerbers", "-l", LAYERS, "-o", gerb + "/", SRC)
run(
    "kicad-cli",
    "pcb",
    "export",
    "drill",
    "--format",
    "excellon",
    "--excellon-units",
    "mm",
    "--excellon-zeros-format",
    "decimal",
    "--excellon-oval-format",
    "alternate",
    "--excellon-separate-th",
    "--drill-origin",
    "absolute",
    "-o",
    gerb + "/",
    SRC,
)
files = sorted(os.listdir(gerb))
with zipfile.ZipFile(os.path.join(OUT, f"{NAME}-gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(gerb, f), f)
for f in files:
    os.remove(os.path.join(gerb, f))
os.rmdir(gerb)

# 3. The parts. Positions from KiCad's own position file (as the Gerbers have them).
pos_csv = os.path.join(OUT, "pos.csv")
run(
    "kicad-cli",
    "pcb",
    "export",
    "pos",
    "--format",
    "csv",
    "--units",
    "mm",
    "--side",
    "both",
    "--exclude-dnp",
    "-o",
    pos_csv,
    SRC,
)
pos = {r["Ref"]: r for r in csv.DictReader(open(pos_csv))}
os.remove(pos_csv)

board = pcbnew.LoadBoard(SRC)
fps = sorted(board.GetFootprints(), key=lambda f: natural(f.GetReference()))
groups, cpl, hand = OrderedDict(), [], OrderedDict()
for fp in fps:
    ref = fp.GetReference()
    if fp.IsDNP():
        continue
    name = fp.GetFPID().GetLibItemName().wx_str()
    lcsc = fp.GetFieldText("LCSC").strip() if fp.HasFieldByName("LCSC") else ""
    if lcsc:
        if fp.IsExcludedFromBOM() or ref not in pos:
            sys.exit(f"{ref} has an LCSC number but is left out of the BOM or the position file")
        g = groups.setdefault((lcsc, fp.GetValue(), name), [])
        g.append(ref)
        p = pos[ref]
        cpl.append(
            [
                ref,
                name,
                f"{float(p['PosX']):.4f}mm",
                f"{float(p['PosY']):.4f}mm",
                "Top" if p["Side"] == "top" else "Bottom",
                f"{rotation(name, float(p['Rot'])):.1f}",
                fp.GetValue(),
            ]
        )
    else:
        what = fp.GetFieldText("Description") if fp.HasFieldByName("Description") else ""
        key = (fp.GetValue(), name)
        hand.setdefault(key, []).append(ref)

with open(os.path.join(OUT, f"{NAME}-bom.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (lcsc, value, name), refs in groups.items():
        w.writerow([value, ",".join(refs), name, lcsc])

with open(os.path.join(OUT, f"{NAME}-cpl.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Footprint", "Mid X", "Mid Y", "Layer", "Rotation", "Comment"])  # (as JLCPCB took
    # from EasyEDA on a past order: Footprint and Comment are for reading the preview by)
    w.writerows(cpl)

with open(os.path.join(OUT, f"{NAME}-hand.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Qty", "Designator", "Part", "Footprint"])
    for (value, name), refs in hand.items():
        w.writerow([len(refs), ",".join(refs), value, name])
        for r in refs:
            for qty, part in EXTRAS.get(r, []):
                if qty:
                    w.writerow([qty, f"(for {r})", part, ""])
                else:
                    w.writerow(["", f"(for {r})", part, ""])

n_jlc = sum(len(r) for r in groups.values())
print(f"{n_jlc} parts in {len(groups)} lines for JLCPCB; {sum(len(r) for r in hand.values())} by hand -> {OUT}")
