# OpenSCAD: the box and the frame

The 3D-printed frame that goes inside the junction box. It floats: nothing fixes it to the box. It is held by
its fit at the eight corners of the inside (the four at the floor, and the four under the lid), and it locates
the PCB and holds the quick-release lever connectors for the connections to the machine.

| | |
|---|---|
| `junction_box.scad` | the box, a Spelsberg i16-L. The inside is modelled from Spelsberg's DXF, to fit the frame to; the outside more roughly. Not for printing |
| `modules.scad` | rough models of the ready-made modules (ESP32 dev board, e-paper, power supply), the relays (each, and the two in their overlapped footprint: `relays_overlapped("SLA"/"SRD"/"both")`), the current transformer, the 12 mm push buttons (`push_button(panel, lead_room)`), and the RFID reader (`rdm6300()`), its antenna lead's plug (`rdm_antenna_plug()`) and its antenna (`rdm_antenna()`), and the 5-way lever terminal block (`lever_block(lever_angle)`, its levers lifted by `lever_angle`), from [`../modules.md`](../modules.md). The relays' and the transformer's origins are pin 1 of their KiCad footprints, so they go where the footprint goes |
| `layout.scad` | the box with a placeholder PCB, the modules, and a window in the lid for the display. Move things about here; the frame will be made to fit. Anything that runs into the box shows red, and the window shows where it meets the lid's recesses |
| `light_pipes.scad` | the two light pipes' profiles, laid flat for laser cutting from 3 mm acrylic, as DXF or SVG. Their shape is set in `layout.scad`. `kerf` (0.15, the beam's width) moves the outline out by half of it; set it to 0 if the cutter compensates itself |
| `skeleton.scad` | the frame, in three printed parts (a lower frame, a deck and a hinged flap): holds the PCB, the display, the RFID antenna, the light pipes, the lever block and a piezo disc in place, the buttons being the only things in the lid. `part` = "lower", "deck" or "flap" gives each the way up it prints, "check" what they run into. See [The skeleton](#the-skeleton) |
| `pcb_dummy.scad` | a stand-in for the populated PCB, to print for a trial fit (`out/pcb_dummy.stl`): the board, 1.6 thick, with the RFID plug's cut-out; the parts soldered to it as rough envelopes (the SMD parts to their courtyards at typical heights, the pin headers, the fuse, stubs of the mains wires); and holes 0.4 mm over their drills for the parts to be fitted for the trial: the ESP32, the RFID reader, the power supply (and its mounting holes, for the frame's nubs), the relay and the CT. `tails = true` adds the other parts' lead tails underneath (they need supports) |
| `pcb_holes.scad` | the board's through-hole pads (with their drills), bare holes and footprints' courtyards, from KiCad (`../kicad/tools/export_scad.py` writes it): for the skeleton to keep clear of the lead tails and to locate on the holes, and for `pcb_dummy.scad`. Don't edit it: make it again |
| `fit_test.scad` | thin test rings, the shape of the inside at the floor and under the lid, to find the clearance that fits a real box |
| `lib/` | third-party OpenSCAD libraries (BOSL2, for example), as git submodules, so a checkout renders without anything else installed. None yet |
| `out/` | rendered STL/3MF, images and drawings. Made again from the `.scad` files, so not checked in |

All the files share the box's coordinates: the origin at the centre of the underside of the base, X along the
box (130 mm), Y across it, Z up. Inside, the floor is at z = 3.5, the base's wall ends at z = 27.8, and the
underside of the lid is at z = 36.

Every measurement taken from something real (the box, the board, a connector) goes in with a note of where it
came from: the DXF, measured off a drawing to scale (approximate), or calipers. The drawings are in
[`../reference/`](../reference/README.md). The PCB's outline and mounting holes will come from the KiCad board in
[`../kicad/`](../kicad/README.md): export them from there rather than typing them in twice.

## The box

The inside, from the DXF (`reference/enclosure/*_ADXF_V1.dxf`, the dimension sheet at 1:1, read to 0.01 mm):

| | |
|---|---|
| Inside wall at the floor | 120.0 × 75.0, corner radius 4.21 |
| Inside wall at its top (z 27.8) | 120.43 × 75.42, corner radius 4.42: hardly tapered |
| Lid, inside | 75.0 across where it meets the base, 73.9 at the top; corner radius 4.5 |
| Ribs | 8, triangular: 4.09 out from the wall at the floor, nothing at the top. Two on each end wall (y = ±11.0) and two on each long wall (x = ±12.25), 1.5 thick |
| Entry inserts | inside, each stands proud as a boss round the entry (z 16.25), 12 across and 3.5 proud, for both sizes (measured: the DXF's two shallow rings, radius 5.95 by 0.86 and 4.0 by 1.96, understate it) |
| Bumps | 12, 0.75 proud, from z 5.0 to 9.3: four on each long wall (x = ±37.0, ±52.4), two on each end wall (y = ±29.5), the end ones 1.5–6 mm from the corners |
| Floor | screw holes in two opposite corners, (−54.7, 32.2) and (54.7, −32.2), 2.8 mm from both walls; three knock-outs at y = −21 |

`jb_cavity(clearance)` is the space a frame can use: inside the walls, clear of the ribs, inserts, bumps and
knock-outs, with `clearance` all round. `drop = true` also takes out the space under each boss and bump, for a
frame that's lowered in past them; `open` leaves out the bosses of entries whose insert is taken out for a gland.
Make the frame as `intersection() { frame(); jb_cavity(0.2); }`, and it
keeps that clearance everywhere, with exact corners. It leaves room for screw heads in the floor's screw holes
unless told not to (`floor_screws = false`), in case a box is screwed down through its floor rather than by its
lugs.

The outside, also from the DXF, in enough detail to place things on it:

| | |
|---|---|
| Undercut | the walls' outside is set back 3.5 mm under the rim (123 × 78, corner radius 6) up to z 26.44; the rim's underside slopes out to full size (130 × 85) by z 26.94. The entries' membranes are on the set-back face |
| Lid | the top edge rounded, radius 2, round a flat 126 × 81 (corner radius 7.5). Recessed 0.3 into the top: a strip 8 wide down the middle from y = −21 to the back edge, widening to a triangle (±24.55 at the front edge) where the maker's marks are; and a label recess, x −59.0 to −34.7, y 18.2 to 36.5. Two prising notches in the skirt on each long side, at x = ±50 |

`jb_lid_recesses_2d()` and `jb_lid_flat_2d()` are those as 2D outlines, for checking a window against.

**The arrangement** in `layout.scad` (top view; "front" is −Y, the lid's triangle edge; "right" is +X):

| Where | What |
|---|---|
| Along the left-hand end, low voltage | the ESP32 along Y on standard 8.5 mm sockets, its antenna towards the back, its socket rows clear of the end wall's ribs; the RFID reader along Y, soldered to the PCB on its own headers between the ESP32's socket rows, under its board (1.9 mm below it) |
| Right of the ESP32 | the power supply across the middle, along X, its AC end at the right with the rest of the mains; the relay (a Songle SRD) in front of it, under the display, its contacts to the right; the current transformer behind it at the back edge, clear of the display, its hole along Y |
| Right of the PCB | the 5-way lever terminal block on its side, long side along Y, levers facing right (wired before it goes in, so they never need lifting in the box); the right-hand end otherwise clear for the mains cables |
| Under the lid | the display at the front left, as far left as the lid allows (0.5 mm from its wall), its connector over the ESP32; the RFID antenna at the back left, over the ESP32, overlapping the lid's label recess (where to tap), its back edge clear of the back wall's entry bosses; the two buttons in a column at the right, 20 mm apart, as far into the front corner as they go (their nuts at least 0.3 mm from the lid's front wall, flats towards the end wall). Each sits in a D-shaped hole that its shoulder locates in, the flat towards the end wall. The two light pipes: laser-cut 3 mm acrylic, each flat in an XZ plane. From its LED at the back of the PCB, beside the ESP32's board, up and across over the ESP32 just under the lid (inside the RFID antenna's open middle), and up through a rectangular hole (4.4 × 3.4) 1 mm right of the label recess. 45° faces at the bends; the end that shows stands 0.5 proud, serrated (0.5 mm teeth) to spread the light. Glued into the lid |

**The PCB is raised**: 84 × 60, from x = −56 to 28 and y = −29 to 31, its underside at z 11.9, 8.4 above the
floor. That's for the RFID reader: soldered to the PCB, P2's plastic sits on the PCB's top, and the antenna lead's
plug, pushed onto P2 from below through the cut-out, needs 9.5 under it (8 for the plug, 1.5 for its wires to
turn). At this height that ends 0.5 above the floor. Raising the PCB 5.9 mm is why the display moved left (so
its connector, 3.6 deep, is over the ESP32, at z 29, and not the power supply, at 31.0), and why the CT is at the
back: its top, at z 32.7, would be 0.6 below the display. The relay's (29.3) and the power supply's (31.0) clear it. It also leaves the frame 8.4 under the PCB, and the leads'
tails clear of the floor.

Kept clear (orange ghosts, checked like the modules): a cable gland in the front's right-hand large entry
(x 24.5), its thin hexagon nut (24 across the flats, 6 deep, a flat towards the floor, which it clears by 0.75)
and the cable leaving it (⌀9, 15 further); and a cable coming in a short way (⌀9, 15) through the right-hand end's
front small entry and the front's right-hand small entry. `entry_keepouts` lists them. (A gland in the right-hand
end's middle entry would put its cable into the terminal block.)

What the checks find: nothing overlaps. Two things run into the box: the ESP32's antenna end, into the back
wall's left-hand entry boss (0.25 mm: see the skeleton's open problem, below), and the gland's nut, into the
rib beside its entry: every large entry has a rib within 14 mm of its centre, so wherever a gland goes, the rib
beside it needs paring back where the nut sits. On top of the lid, the bezels are clear of everything; the window
crosses the triangle and the strip, as intended.

**The RFID reader on sockets instead** (not used: it's soldered down, and only the ESP32 is on sockets).
`rdm_socket_h = 8.5` puts the reader on 8.5 mm sockets: its antenna plug
then ends just above the PCB, which needn't be raised for it, but the reader's parts reach 12.6 above the PCB's
top, and the ESP32 above it needs 17 mm sockets (two 8.5 mm stacked). `rdm_plug = false` leaves the plug off, for
the antenna's leads soldered to P2.

**The display's window.** `epaper_xy` and `epaper_rotation` place the display under the lid, and `window_xy`,
`window_size` and `window_r` the window (by default over the panel's active area, 48.55 × 23.71, with
`window_margin` all round). On top of the lid the recesses are tinted blue; the window shows orange where it
crosses one (here the triangle and the strip, as intended), red where it runs off the flat onto the rounded edge;
and the log says whether all of the active area shows.

**The buttons.** `buttons` places them through the lid, each with its colour; their holes are cut in it, and their
bezels are checked on top as the window is. Under the lid they go into the collision and overlap checks. Each
needs 12 mm under the lid, which only the right-hand end has here, beside the terminal block; the leads have to
leave the tabs sideways. `button_lead_room` reserves room below the tabs for leads
hanging down.

**Assumed, not in the DXF:** the lid's taper along the box (only its taper across the box is in the section); the
long walls' bumps' height (the same as the end walls'); the ribs as 1.5 thick all the way up (they thin to 1.0 at
the top); the label recess's depth (the same as the strip's); the notches on the back as well as the front, and
how deep they go; that the DXF's top view and interior view are the same way round (so the label recess is at the
−X, +Y corner); where the display's active area sits on its glass (centred). **Scaled:** the size of the entries'
rings outside, the knock-outs' height, the skirt under the base, and the room for a screw head.

**Tolerance.** The DXF gives the moulding's nominal sizes. A real box can be a few tenths of a millimetre out, and
a print shrinks or spreads too. Before making a frame with a tight fit, print `fit_test.scad`'s rings and try
them in a real box. They're thin and quick to print: a 3 mm ring of the inside's shape at the floor, notched
round the ribs and bumps, and another for under the lid, printed upside down. Change `clearance` until they sit
without rocking, and make the frame with the same.

## The skeleton

`skeleton.scad`: the frame that floats in the box and holds everything but the buttons, which are the only things
fixed in the lid. Three printed parts:

| Part | What it is | Prints |
|---|---|---|
| Lower frame (`part = "lower"`) | stands on the floor; takes the PCB, the piezo disc and the lever block. Nothing of it is over the PCB, so the PCB drops in from above | floor down, no supports |
| Deck (`part = "deck"`) | the display's tray and the antenna's mount, joined, with the light pipes' block; right of the antenna, a plate over the power supply, cut away over the CT, from the beam behind the display across to the hinge, its back-right corner cut off diagonally so that a band runs on from the hinge to the back wall's peg; sits on the lower frame's uprights | on its underside (z 31.7), which is flat all over, so no supports |
| Flap (`part = "flap"`) | hinged to the deck along the display's right-hand end and on over the power supply, 36 mm of hinge in nine knuckles (five on the deck, four on the flap); closed, it cups the lever block's top. Its arm is 3.6 mm deep along the hinge, down to the knuckles' bottoms | upside down, on its top |

Every piece is cut to `jb_cavity(clearance, drop = true)`: clear of the walls, ribs, entry bosses, bumps,
knock-outs and the floor's screw heads, and of the space under each boss and bump, so the frame can be lowered
straight in past them.

**Putting it together:**

1. Glue the piezo disc into its recess: it faces the entry, and can't be reached once the frame is in.
2. Drop the PCB in: its front edge in under the lip along the front first, then its back edge down past the
   three snap clips. The power supply's posts have rounded nubs that go up through it into the supply's
   mounting holes (so fit the supply, on its headers, after the PCB is in). Plug the ESP32 into its sockets, and the antenna's lead onto the RFID reader from below, laying it in the channel under the frame and out through the slot in the ring at the back.
3. Lower the frame into the box.
4. Press the lever block, wired outside the box, into its recess. Press the deck onto its six pegs, the display
   onto its nubs and the antenna over its wall, its leads at the back: they come out of the coil's outside and drop down
   behind the frame, between the back wall's two left-hand bosses, then along the channel under the frame to the RFID
   reader's plug. Drop the light pipes into their slots. Close the flap over the lever block: the lid, 0.4 mm above it,
   keeps it closed. The flap's hinge pin is a length of 1.75 mm filament through the nine knuckles (36 mm).

| What | How it's held |
|---|---|
| Base | a ring round the walls, 8 wide and 3.5 high, with a boss 3 mm thick round each of the box's ribs (5.5 high) |
| Uprights | the back-left and front-left corners and a wall along the front (the piezo's in it), up to the deck; a wall at the back, right of the ESP32's end, up to the deck; the back-right corner up to the lid; the front-right corner, up under the Stop button's body, braced along both walls up to z 10 and tied to the lever block's recess by a plate on the floor (all of it under the cables' kept-clear spaces) |
| Floor screws | over the room for each of the floor's two screw heads (⌀8.6, up to z 6.8, cut from the ring), a cap 2 mm wider all round and 1.5 mm over it (`screw_cap`), up to z 8.3, with blind holes for the RFID reader's header pins above the back-left one |
| PCB | dropped in. Its front edge goes under a lip along the front wall's foot (a ledge under it, a lip over it, 0.15 clear); its back edge snaps past three clips (a tab that flexes outwards, a ledge under the board and a rounded bead over it), clear of the CT. Four posts under the power supply's mounting holes, with rounded nubs up through the PCB and the 2.5 mm gap into the supply's holes; a post under the left edge and a ledge under the back-left corner; bars on the floor |
| Deck | six pegs (2.4 mm, a friction fit: `peg_fit`, 0.15 by default, is how much wider the holes are) up from the uprights into holes in it: through the tray under the display, 1.45 mm deep (the tray is 1.55 thick), and 4 mm deep in pads at the back |
| Display | on the deck's tray, its four holes on nubs as wide as the holes (no clearance), so that it's a friction fit and doesn't drop out when the box is turned over. They're rounded over at the top, and rise to 0.2 mm under the lid |
| RFID antenna | its coil drops over a wall inside it (1.6 thick, 0.25 clear, a 0.6 lead-in at the top), on a ring under it. Its leads come out of the coil's outside, half way along its back side (x −34), and drop straight down behind the frame, between the back wall's two left-hand entries' bosses (x −38.8 to −30.5) and past the ESP32's end (2 mm or more from the wall). At the floor, a slot through the ring at the wall, then a tunnel under the ring and the floor bar (3 wide, 1.5 high), lead them on under the PCB towards the reader's plug, at (−34.7, −5.5). The wall also has a gap half way along its front side, should the leads come from the coil's inside; the back side's is filled in by the light pipes' block. The deck's back-left corner is solid round the coil's corner (under it, and outside it up to the lid), with a rail up the coil's left side, joining the back-left peg's pad to the rest |
| Light pipes | across the antenna's middle, a bridge from its front side to a solid block round the pipes' runs, with a slot for each that it drops into from above: the pipe's profile swept up, 0.2 mm clear at the sides and ends. The run (and the chamfer under the stem) rests on the slot's floor and the leg goes on down through the deck to its LED, so the pipes stand in place without the lid; its holes take their tops |
| Lever block | cupped top and bottom: a recess in the lower frame round its bottom, and a cup on the flap round its top, each 3.3 mm up (or down) its sides, short of the levers, and a tight fit (`block_fit`, 0 by default). Both are open at the ends' base side, 7 mm, for the wires to come out. The flap's cup has no wall on the block's base side: that wall would hit the block's top edge as the flap swings shut. Its wall on the levers' side is 0.75 thick, under the Fault button's nut and washer (0.25 and 0.05 clear) |
| Piezo | a 27 mm disc, upright, facing the front wall's left-middle entry (x = −24.5), 0.35 off the entry's boss. Knock the membrane out, or pierce it, for the sound. It's glued by its rim into a circular recess in the front wall: a ledge 1.2 wide round its edge, and behind the rest of it, room to flex and for the solder joints (1.4 deep), opening through the wall above the PCB's edge for the wires |

The lever block is back where it was before the tab (its base at x 28.1, 0.1 off the PCB's edge): its lever
side is 1.0 clear of the Fault button's nut.

**Checks.** `part = "check"` shows what the parts run into (with `check_part` set to "lower", "deck" or "flap"
to check one alone), and the three parts against each other. As drawn, the only things it finds are where things
touch by design: the deck sitting on the uprights, the display's holes on their nubs and, with `block_fit` at 0,
the lever block in its recess and cup. `part = "drop"` shows anything of the lower frame over the parts the PCB
carries as it's dropped in: nothing. `part = "swing"` shows what the flap, opened `flap_open` degrees, runs
into: nothing (at about 10° it just touches the Fault button's nut, without overlapping it).

**The largest piezo:** 27 mm. Upright against a wall it has to fit between the floor and whatever is above: at
the front-left entry, the deck (z 31.7), so 27.5 mm from z 3.8 to 31.3. The front's middle entry would put it into
the gland's nut; the back's are behind the CT and the N wire's run to the lever block, or under the ESP32's board;
the left end has only 4 mm between the wall and the ESP32; the right end is the wiring's. A 27 mm brass disc is a
stock size (its ceramic is about 20 mm); 35 mm won't fit anywhere upright.

**Open problem: the ESP32 and the back-left entry's boss.** With the bosses measured at 12 mm across and 3.5 proud,
the ESP32's antenna end, which overhangs the PCB's back edge to y 35.3 with its underside at z 22.0, is over the
back wall's left-hand boss (x −44.8, tip at y 34.0, top at z 22.25): 0.25 mm into it, as modelled. `layout.scad`
shows it in red. The bosses' inner faces aren't flat, so it may clear; if not, move the ESP32 about 2 mm forward
on the PCB, or raise the PCB 0.6 mm.

**The power supply on header spacers.** It stands on single 2.54 mm header pins, their plastic (2.5 mm) between
its board and ours, as the ESP32 and the RFID reader do, short ends down through our board. As measured, it's
16.6 mm overall: 1.6 mm of parts under its board, 1.6 mm of board and 13.4 mm above. So its parts below clear
our board by 0.9 mm, and its top is at z 31.0. The deck's underside is at z 31.7 all over (it was 31.2 before
the supply was raised), leaving 0.7 mm. The deck is 3.9 mm thick over it. A module built to the drawing's 15 mm wouldn't fit:
measure each one before fitting it.

**Printing:** the deck and the lower frame print without supports; the flap upside down. Export each with
`part` set, e.g. `openscad -o out/skeleton_lower.stl -D 'part="lower"' skeleton.scad`.

## Rendering

The GUI needs nothing: open `layout.scad` and press F5. The variables at the top of each file (`show_lid`,
`lid_lift`, `cut_away`, `show_cavity`, ...) are in the Customizer too.

From the command line, from this folder (this machine's OpenSCAD is a nightly build, `openscad-nightly`):

```
openscad-nightly --backend=manifold -o out/layout.png --imgsize=1400,1000 --camera=0,0,12,55,0,30,300 -D show_lid=false layout.scad
openscad-nightly --backend=manifold -o out/fit_floor.stl -D 'part="floor"' -D clearance=0.2 fit_test.scad
openscad-nightly --backend=manifold -o out/fit_lid.stl -D 'part="lid"' -D clearance=0.2 fit_test.scad
```

`layout.scad` colours magenta any two modules that run into each other, and red anything that runs into the
box. A collision is usually hidden inside the parts, so each is also drawn as a flat marker of its outline just
above the closed lid. With the parts' leads at full length, the relay's and the transformer's reach the floor's
knock-out rings (by up to 0.4 mm): trimmed after soldering, as they will be, they clear.

`layout.scad` reports the room inside at the PCB's height (between the walls and between the ribs), notes if the
PCB needs notches for the ribs, and colours red anything that runs into the box. It doesn't check modules
against each other.
