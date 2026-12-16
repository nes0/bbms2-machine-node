"""Dump the board's geometry for the router: pads (as polygons), tracks, Edge.Cuts, holes, rule areas.

python3 export.py IN.kicad_pcb geom.json
"""

import json
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
out = {"pads": [], "tracks": [], "vias": [], "edges": [], "holes": [], "keepouts": []}
for fp in b.GetFootprints():
    for p in fp.Pads():
        layers = [ly for ly, n in ((pcbnew.F_Cu, "F"), (pcbnew.B_Cu, "B")) if p.IsOnLayer(ly)]
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            out["holes"].append({"x": mm(p.GetPosition().x), "y": mm(p.GetPosition().y), "d": mm(p.GetDrillSize().x)})
            continue
        polys = {}
        for ly in layers:
            ps = p.GetEffectivePolygon(ly, pcbnew.ERROR_INSIDE)
            o = ps.Outline(0)
            polys["F" if ly == pcbnew.F_Cu else "B"] = [
                (mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())
            ]
        out["pads"].append(
            {
                "ref": fp.GetReference(),
                "num": p.GetNumber(),
                "net": p.GetNetname(),
                "x": mm(p.GetPosition().x),
                "y": mm(p.GetPosition().y),
                "polys": polys,
                "smd": p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD,
            }
        )
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.Edge_Cuts:
            out["edges"].append(
                {
                    "a": (mm(g.GetStart().x), mm(g.GetStart().y)),
                    "b": (mm(g.GetEnd().x), mm(g.GetEnd().y)),
                    "kind": g.GetShapeStr(),
                }
            )
    for z in fp.Zones():
        if z.GetIsRuleArea():
            o = z.Outline().Outline(0)
            out["keepouts"].append(
                {
                    "name": z.GetZoneName(),
                    "tracks": z.GetDoNotAllowTracks(),
                    "vias": z.GetDoNotAllowVias(),
                    "layers": [n for ly, n in ((pcbnew.F_Cu, "F"), (pcbnew.B_Cu, "B")) if z.IsOnLayer(ly)],
                    "poly": [(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())],
                }
            )
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        out["edges"].append(
            {
                "a": (mm(d.GetStart().x), mm(d.GetStart().y)),
                "b": (mm(d.GetEnd().x), mm(d.GetEnd().y)),
                "kind": d.GetShapeStr(),
            }
        )
for z in b.Zones():
    if z.GetIsRuleArea():
        o = z.Outline().Outline(0)
        out["keepouts"].append(
            {
                "name": z.GetZoneName(),
                "tracks": z.GetDoNotAllowTracks(),
                "vias": z.GetDoNotAllowVias(),
                "layers": [n for ly, n in ((pcbnew.F_Cu, "F"), (pcbnew.B_Cu, "B")) if z.IsOnLayer(ly)],
                "poly": [(mm(o.CPoint(i).x), mm(o.CPoint(i).y)) for i in range(o.PointCount())],
            }
        )
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        out["vias"].append(
            {
                "x": mm(t.GetPosition().x),
                "y": mm(t.GetPosition().y),
                "d": mm(t.GetWidth(pcbnew.F_Cu)),
                "net": t.GetNetname(),
            }
        )
    else:
        out["tracks"].append(
            {
                "a": (mm(t.GetStart().x), mm(t.GetStart().y)),
                "b": (mm(t.GetEnd().x), mm(t.GetEnd().y)),
                "w": mm(t.GetWidth()),
                "layer": "F" if t.GetLayer() == pcbnew.F_Cu else "B",
                "net": t.GetNetname(),
            }
        )
json.dump(out, open(sys.argv[2], "w"))
print(
    len(out["pads"]),
    "pads",
    len(out["edges"]),
    "edges",
    len(out["keepouts"]),
    "keepouts",
    len(out["holes"]),
    "holes",
    len(out["tracks"]),
    "tracks",
)
