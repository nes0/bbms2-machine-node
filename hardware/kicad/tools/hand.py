"""The tracks laid by hand: the mains (wide, on both layers where they carry the load), the relay's coil pins out
of COM's neighbourhood, the top-layer keep-out under the power supply, and the rule area 'Relay coil end'.

    python3 hand.py IN.kicad_pcb OUT.kicad_pcb

The coordinates are the box's (X = 100 + x, Y = 100 - y) and are written for the parts where they are now: move
the relay, the fuse, the power supply or a mains pad, and these need changing to match."""

import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(100 + x), mm(100 - y))


def track(net, pts, w, layers):
    for L in layers:
        for a, c in zip(pts, pts[1:], strict=False):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(P(*a))
            t.SetEnd(P(*c))
            t.SetWidth(mm(w))
            t.SetLayer(pcbnew.F_Cu if L == "F" else pcbnew.B_Cu)
            t.SetNet(b.FindNet(net))
            b.Add(t)


FB = ("F", "B")
# L in: COM out through the dam's open side (3 mm between its arms), then 4 mm east to J1; F1's pad down to it.
track("/L_IN", [(-9, -19.4), (-2.4, -19.4)], 3.0, FB)
track("/L_IN", [(-2.4, -19.4), (20.0, -19.4), (24.5, -18.8)], 4.0, FB)  # up a little at J1, clear of J3
track("/L_IN", [(11.2, -12.3), (11.2, -19.4)], 2.0, FB)
# L out: NO east along the front to J3, 2.8 mm clear of L in.
track("/L_LOAD", [(5.15, -25.45), (7.5, -26.2)], 3.0, FB)  # 3 mm off NO, 2.5 clear of L in
track("/L_LOAD", [(7.5, -26.2), (24.5, -26.2)], 4.0, FB)
# The supply's line, from F1 under the supply's AC end, inside its mounting hole: bottom layer only.
track(
    "/L_PSU", [(26.44, -12.3), (21.3, -8.3), (21.3, -2.0), (25.2, -0.44)], 2.0, ("B",)
)  # inside the supply's mounting hole
# N: J2 to J8 behind the supply, 7 mm from the CT's pins; and J2 down to the supply's N pin, bottom layer.
track("/N", [(24.5, 18.5), (21.5, 16.0), (9.4, 16.0), (9.4, 16.95)], 3.0, FB)
track("/N", [(24.5, 18.5), (21.3, 15.3), (21.3, 6.2), (25.2, 4.64)], 2.0, ("B",))
# The coil's pins, west out of COM's neighbourhood, outside the dam.
track("/RELAY_COIL", [(-7.05, -25.45), (-16.6, -25.45)], 0.5, ("F",))
track("+5V", [(-7.05, -13.45), (-16.6, -13.45)], 0.5, ("F",))
# A plain rule area round the coil's end of the relay, for the DRC rule that lets the coil's tracks pass L in at
# the relay's own spacing.
z = pcbnew.ZONE(b)
z.SetIsRuleArea(True)
z.SetLayerSet(pcbnew.LSET.AllCuMask())
z.SetZoneName("Relay coil end")
z.SetDoNotAllowTracks(False)
z.SetDoNotAllowVias(False)
z.SetDoNotAllowCopperPour(False)
z.SetDoNotAllowPads(False)
z.SetDoNotAllowFootprints(False)
o = z.Outline()
o.NewOutline()
for x, y in [(-17.0, -27.5), (-2.0, -27.5), (-2.0, -11.3), (-17.0, -11.3)]:
    o.Append(mm(100 + x), mm(100 - y))
b.Add(z)
# No top-layer copper under the power supply (its solder side sits on it), but for its own pins.
z = pcbnew.ZONE(b)
z.SetIsRuleArea(True)
z.SetLayer(pcbnew.F_Cu)
z.SetZoneName("Under the power supply")
z.SetDoNotAllowTracks(True)
z.SetDoNotAllowVias(True)
z.SetDoNotAllowCopperPour(True)
z.SetDoNotAllowPads(False)
z.SetDoNotAllowFootprints(False)
o = z.Outline()
o.NewOutline()
for x, y in [(-24.1, -10.2), (27.5, -10.2), (27.5, 14.2), (-24.1, 14.2)]:
    o.Append(mm(100 + x), mm(100 - y))
b.Add(z)
b.Save(sys.argv[2])
print("hand tracks laid")
