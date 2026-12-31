"""Add the router's tracks and vias to the board; with --pour, pour ground on both layers, stitch the two pours
together with vias, and fill.

    python3 apply.py IN.kicad_pcb routes.json OUT.kicad_pcb --pour

IN's project files (IN.kicad_pro, IN.kicad_dru) must be beside it: the fill keeps the custom rules (6 mm from
mains) only if they are loaded."""

import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
r = json.load(open(sys.argv[2]))
mm = pcbnew.FromMM


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


for t in r["tracks"]:
    tr = pcbnew.PCB_TRACK(b)
    tr.SetStart(V(*t["a"]))
    tr.SetEnd(V(*t["b"]))
    tr.SetWidth(mm(t["w"]))
    tr.SetLayer(pcbnew.F_Cu if t["layer"] == "F" else pcbnew.B_Cu)
    tr.SetNet(b.FindNet(t["net"]))
    b.Add(tr)
for v in r["vias"]:
    via = pcbnew.PCB_VIA(b)
    via.SetPosition(V(v["x"], v["y"]))
    via.SetWidth(mm(v["d"]))
    via.SetDrill(mm(v["drill"]))
    via.SetNet(b.FindNet(v["net"]))
    b.Add(via)
if "--pour" in sys.argv:
    for L in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b)
        z.SetLayer(L)
        z.SetNet(b.FindNet("GND"))
        z.SetZoneName("GND")
        z.SetLocalClearance(mm(0.3))
        z.SetMinThickness(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        for x, y in [(44, 69), (128, 69), (128, 129), (44, 129)]:
            o.Append(mm(x), mm(y))
        b.Add(z)
    # Run DRC once first: that sets up the board's DRC engine with the project's custom rules, which the zone
    # filler then uses (otherwise it fills to the netclass clearances only).
    pcbnew.WriteDRCReport(b, sys.argv[3] + ".drc.rpt", pcbnew.EDA_UNITS_MM, False)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    # Stitch the two ground pours together: a via wherever both have room for it, on a 3 mm grid, plus one in
    # any piece of either pour that has none yet.
    import math

    gz = [z for z in b.Zones() if z.GetZoneName() == "GND"]

    def fills(L):
        return [z.GetFilledPolysList(L) for z in gz if z.IsOnLayer(L)]

    FF, FB = fills(pcbnew.F_Cu), fills(pcbnew.B_Cu)
    R_ = 0.3 + 0.25

    def inside(polys, x, y):
        pts = [(x, y)] + [(x + R_ * math.cos(a), y + R_ * math.sin(a)) for a in [k * math.pi / 4 for k in range(8)]]
        return all(any(ps.Contains(pcbnew.VECTOR2I(mm(px), mm(py))) for ps in polys) for px, py in pts)

    n = 0
    for i in range(int(84 / 3) + 1):
        for j in range(int(60 / 3) + 1):
            x, y = 45.5 + 3 * i, 70.5 + 3 * j
            if inside(FF, x, y) and inside(FB, x, y):
                via = pcbnew.PCB_VIA(b)
                via.SetPosition(V(x, y))
                via.SetWidth(mm(0.6))
                via.SetDrill(mm(0.3))
                via.SetNet(b.FindNet("GND"))
                b.Add(via)
                n += 1
    print("stitching vias", n)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    # Then any piece of either pour with no via in it yet gets one, where the other layer's pour is there too.
    FF, FB = fills(pcbnew.F_Cu), fills(pcbnew.B_Cu)
    vias = [t_.GetPosition() for t_ in b.GetTracks() if t_.GetClass() == "PCB_VIA" and t_.GetNetname() == "GND"]
    extra = 0
    for polys, _other in ((FB, FF), (FF, FB)):
        for ps in polys:
            for k in range(ps.OutlineCount()):
                o = ps.Outline(k)
                if any(o.PointInside(v) for v in vias):
                    continue
                bb = o.BBox()
                x0, y0 = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())
                x1, y1 = pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())
                done = False
                yy = y0
                while yy <= y1 and not done:
                    xx = x0
                    while xx <= x1 and not done:
                        if o.PointInside(V(xx, yy)) and inside(FF, xx, yy) and inside(FB, xx, yy):
                            via = pcbnew.PCB_VIA(b)
                            via.SetPosition(V(xx, yy))
                            via.SetWidth(mm(0.6))
                            via.SetDrill(mm(0.3))
                            via.SetNet(b.FindNet("GND"))
                            b.Add(via)
                            vias.append(via.GetPosition())
                            extra += 1
                            done = True
                        xx += 0.25
                    yy += 0.25
    print("vias for the pours' loose pieces", extra)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(sys.argv[3])
print("applied", len(r["tracks"]), "tracks", len(r["vias"]), "vias")
