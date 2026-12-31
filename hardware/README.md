# Hardware

The reader's circuit board and the box it goes in. The firmware it runs is in [`../firmware/`](../firmware/README.md);
its GPIO map (the [Hardware](../firmware/README.md#hardware) section there) is what the board has to wire up.

| | |
|---|---|
| [`current_sensor/`](current_sensor/README.md) | the current-transformer circuit: design, part values, simulation |
| [`modules.md`](modules.md) | the ready-made modules' and relays' dimensions and pinouts (ESP32 dev board, e-paper, power supply, relays) |
| [`kicad/`](kicad/README.md) | KiCad 9 project: the schematic and the PCB |
| [`assembly/`](assembly/README.md) | the assembly and installation guides, for volunteers, with their figures (drafts) |
| [`openscad/`](openscad/README.md) | the box, the layout, and the 3D-printed skeleton that holds the PCB, display, antenna, piezo and lever connectors inside the junction box |
| [`reference/`](reference/README.md) | datasheets and other people's drawings, kept locally and **not checked in** |

## The plan

**One PCB, partly populated.** The only circuit built on the board itself is the current sensor (op-amp,
burden, TVS, resistors and capacitors from [`current_sensor/`](current_sensor/README.md)). Everything else is a
ready-made module that plugs or solders onto it, so a reader can be put together quickly:

- **Power supply module**: the machine's supply in, 5 V (or 3.3 V) out
- **ESP32 dev board**, on headers (the GPIO map assumes an `ESP32_GENERIC` board; GPIO 16 and 17 stay free
  for a WROVER)
- **Display module**: the 2.13" 250 × 122 e-paper, on its SPI header
- **Connectors or solder points** for the supply and load wiring, the current transformer, the RDM6300, the
  relay, the sounder and the two push buttons (Stop and Fault)

**The box.** A standard electrical junction box, big enough to take the board. A 3D-printed frame inside it
locates the PCB and holds quick-release lever connectors (the Wago 221 type) for the connections to the host
machine, so a reader can be wired in or swapped out without tools.

## Still to decide

- **Junction box: chosen.** A Spelsberg i16-L, its inside modelled from Spelsberg's DXF in
  [`openscad/junction_box.scad`](openscad/junction_box.scad). Still to do: print the fit-test rings
  ([`openscad/fit_test.scad`](openscad/README.md#the-box)) and try them in a real box, to settle the frame's
  clearance at the corners
- **Power supply: chosen.** An SM-PLG06A, 5 V ([`modules.md`](modules.md#power-supply-sm-plg06a-5-v)), standing
  2.5 mm above the board on four single header pins soldered into both boards (the parts under it need the room), and fed from the machine's mains supply. The module has a fuse of its own; ours, F1, in the line
  before it, only blows if the module fails for good, so it needn't be replaceable. It's an F1.6A ceramic
  fuse, 10 × 3 mm with axial leads, soldered in, fitted by hand: along the right-hand edge beside the module's AC end
- The isolation distances (creepage and clearance) between mains copper and the 5 V side, and the standard
  they come from. They decide how the board is divided between mains and low voltage, and whether it needs slots. The
  draft board assumes 6 mm, clearance and creepage (`kicad/machine-node.kicad_dru`), with all the mains copper at
  the right-hand end, and a slot milled round the relay's COM pin, between its coil pins
  (see [`kicad/README.md`](kicad/README.md#the-board))
- **Relay: chosen.** A Songle SRD (10 A) on the board ([`modules.md`](modules.md#relays-songle-srd-10-a-and-sla-30-a)).
  The SLA (30 A) and a footprint that takes either are in the library, but a 30 A load path needs more copper
  than the board has room for. NC isn't used
- **RDM6300: on the board**, along the left-hand end, soldered to the PCB on its own headers between the ESP32's
  socket rows, under the ESP32 (on standard 8.5 mm sockets); its antenna under the lid at the back left, under the
  lid's label recess. The antenna lead's plug goes onto P2 from below through a cut-out, which is why the PCB is
  raised (its underside 8.4 above the floor). Its TX is 5 V logic: it needs a divider or level shifter to the
  ESP32 (GPIO 27)
- **Where the display and buttons go: on the lid,** wired back: the display at the front, its window crossing the
  lid's triangle; the two 12 mm buttons (one red, one blue) in a column at the right, on fly leads; two light pipes,
  laser cut from 3 mm acrylic, from the relay and power LEDs on the board up through rectangular holes right of
  the lid's label recess. See
  [`openscad/README.md`](openscad/README.md)
- **The mains wiring: at the right-hand end,** the PCB stopping short of it: a 5-way lever terminal block on its
  side, levers facing right (wired before it goes in), and room for a cable gland in the front's right-hand large
  entry and cables in through two small entries. A gland's nut needs the rib beside its entry pared back
- The lever block's five poles, as the draft board has it: L in, L out, N in, N out and PE. The machine's
  neutral comes back through the board (J2 to J8), and J8's wire passes through the CT on its way to the block,
  so the CT measures the load on N rather than L. PE goes straight through the block
