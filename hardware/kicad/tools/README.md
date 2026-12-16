# Tools: routing and silkscreen

Scripts that routed the board and tidied its silkscreen, kept so that it can be done again if the placement
changes. They are a starting point, not a substitute for looking: after any of them, open the board in KiCad.

They run with KiCad 9's Python (`python3` with `import pcbnew` working), except `router.py`, which needs numpy
and doesn't use pcbnew (any Python 3 with numpy: a venv will do).

| | |
|---|---|
| `strip.py` | takes the routing off a board: tracks, vias, the ground pours and `hand.py`'s rule areas |
| `hand.py` | lays the tracks that are drawn by hand: the mains load path (wide, both layers), the supply's feeds, and the relay coil's two short leads; adds the rule areas 'Under the power supply' and 'Relay coil end'. Its coordinates are for the parts where they are now |
| `export.py` | dumps the board's geometry (pads, tracks, edges, holes, rule areas) as JSON for the router |
| `router.py` | a two-layer grid maze router (0.1 mm grid): routes every net that isn't finished, at its class's width, keeping low voltage 6 mm from mains copper |
| `apply.py` | adds the routes to the board, pours ground on both layers, stitches the pours with vias, and fills them with the project's rules |
| `logo.py` | draws the logo (an SVG, `../../reference/bb-logo-ai-traced-2.svg` by default) on the front silkscreen by the fuse, and bigger on the back, with "RFID machine node" under it. Running it again replaces them |
| `pin_labels.py` | labels the pins: on the front, along J4's, the colours of the display's loom (RD, BK, YE, GN, BU, WH, OG, VT), in place of the header outline's edge; on the back, mirrored, every through-hole pin's name (the wires' signals; the ESP32's GPIO numbers; the RFID reader's, power supply's and relay's pins). Each row of pins has its labels in a line on one side. Run it before `silk.py`, which places the references round them. Running it again replaces them |
| `silk.py` | clips footprint outlines off the edges, slots and pads, and places every reference, and each connector's name with its reference ("J5 Stop"), where it can be seen with the modules fitted; parts under the ESP32 get an arrow. Run it after `logo.py` and `pin_labels.py`: it keeps clear of their text. It can be run again on its own output |
| `export_scad.py` | writes `../../openscad/pcb_holes.scad`: the board's through-hole pads (and drills) and bare holes, for the skeleton, and the footprints' courtyards, for the dummy PCB. Run it after moving a part |
| `production.py` | makes `../production/`: checks the board (no DRC errors, matches the schematic; it stops if not), then the Gerbers and drill files (zipped), JLCPCB's BOM and placement file for the parts with an LCSC number, and a list of the rest to fit by hand, with what the modules stand on (the ESP32's sockets, the power supply's single pins). `ROTATE` takes any rotation corrections JLCPCB's preview shows are needed |
| `net_classes.py` | puts the Mains and Power net classes back into the project file. Saving a board from a script can wipe them: run it last, every time |

To route again from the board as it is, in a scratch folder (the project files must be beside each board, or the
custom rules aren't used):

```
K=path/to/hardware/kicad
cp $K/machine-node.kicad_pcb in.kicad_pcb
for f in in placed hand out; do cp $K/machine-node.kicad_pro $f.kicad_pro; cp $K/machine-node.kicad_dru $f.kicad_dru; done
python3 $K/tools/strip.py in.kicad_pcb placed.kicad_pcb
python3 $K/tools/hand.py placed.kicad_pcb hand.kicad_pcb
python3 $K/tools/export.py hand.kicad_pcb geom.json
venv/bin/python $K/tools/router.py geom.json routes.json
python3 $K/tools/apply.py hand.kicad_pcb routes.json out.kicad_pcb --pour
python3 $K/tools/logo.py out.kicad_pcb out.kicad_pcb
python3 $K/tools/pin_labels.py out.kicad_pcb out.kicad_pcb
python3 $K/tools/silk.py out.kicad_pcb out.kicad_pcb
kicad-cli pcb drc --schematic-parity -o drc.rpt out.kicad_pcb
cp out.kicad_pcb $K/machine-node.kicad_pcb && python3 $K/tools/net_classes.py
```

`silk.py` changes footprints' outlines on the board, so KiCad's DRC then says those footprints don't match their
libraries (a warning). Updating a footprint from its library brings its outline back: run `silk.py` again after.
