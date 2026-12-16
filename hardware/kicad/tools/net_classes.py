"""Put the net classes back into the project file. A script that saves the board with pcbnew (board.Save) writes
the project's settings too, and if the board was loaded without its project, the net classes are lost: run this
after any of the other scripts that saves into the project.

    python3 net_classes.py [machine-node.kicad_pro]
"""

import copy
import json
import os
import sys

P = (
    sys.argv[1]
    if len(sys.argv) > 1
    else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "machine-node.kicad_pro")
)
d = json.load(open(P))
ns = d["net_settings"]
default = next(c for c in ns["classes"] if c["name"] == "Default")


def cls(name, **kw):
    c = copy.deepcopy(default)
    c["name"] = name
    c["priority"] = 0 if name == "Mains" else 1
    c.update(kw)
    return c


ns["classes"] = [
    default,
    cls("Mains", clearance=2.5, track_width=2.0, via_diameter=1.2, via_drill=0.6),
    cls("Power", track_width=0.5),
]
ns["netclass_patterns"] = [{"netclass": "Mains", "pattern": p} for p in ("/L_IN", "/L_PSU", "/L_LOAD", "/N")] + [
    {"netclass": "Power", "pattern": p} for p in ("+5V", "GND", "+3V3", "/RELAY_COIL")
]
json.dump(d, open(P, "w"), indent=2)
print("net classes:", [c["name"] for c in ns["classes"]])
