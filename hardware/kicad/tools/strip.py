"""Take the routing off a board, to route it again: every track and via, the ground pours, and the rule areas
hand.py adds. The footprints, outline and slots stay.

    python3 strip.py IN.kicad_pcb OUT.kicad_pcb
"""

import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
tracks = list(b.GetTracks())
zones = [z for z in b.Zones() if z.GetZoneName() in ("GND", "Under the power supply", "Relay coil end")]
for item in tracks + zones:
    b.Delete(item)  # Delete, not Remove: removing and letting Python drop the item crashes pcbnew
b.Save(sys.argv[2])
print("stripped", len(tracks), "tracks and vias,", len(zones), "zones")
