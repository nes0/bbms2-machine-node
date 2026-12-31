# Modules: dimensions

The ready-made modules the PCB carries, with the measurements the footprints and the frame are made from. The
sources are in [`reference/modules/`](reference/README.md), which isn't checked in, so the numbers are copied here.

Each figure says where it came from: **measured** (calipers, on the boards we have), **drawing** (the
manufacturer's dimensioned drawing), or **scaled** (measured off a drawing that doesn't dimension it, so only
approximate: check before relying on it).

## ESP32 dev board (30 pin, USB-C)

An ESP32-WROOM-32 board of the common "DevKit V1" shape: 15 pins on each side, a USB-C socket and EN and BOOT
buttons at one end, a mounting hole in each corner. No manufacturer's drawing could be found.
Source: `reference/modules/ESP32-devkit-30pin-USB-C-pinout.jpg` (a photo with the pinout; no dimensions).

| | | |
|---|---|---|
| Board outline | 28.5 × 51.8 mm | measured |
| Height, including pins | 13 mm | measured |
| Height, without pins | 7 mm | measured (PCB and parts on top: the RF shield, the USB socket) |
| Pin rows | 2 × 15, 25.4 mm (1.0") apart | measured |
| Pin pitch | 2.54 mm | measured |
| Length of a pin row | 35.56 mm (14 × 2.54 between the end pins' centres) | from the pitch |
| Pin rows along the board | offset towards the antenna end: pin 1's centre 6.75 mm from the antenna end, so pin 15's is 9.49 mm from the USB end | measured |
| USB-C socket | in the middle of the other short edge, overhanging it by 1.4 mm | measured |

The USB socket needn't be reached from outside the box: a reader is flashed over USB before it's assembled, and
updated over the network after that.

**Still to measure:** the mounting holes' diameter and centres, and the PCB's thickness.

**Pins**, with the USB socket at the bottom and the parts facing you (as in the photo), top (antenna end) to
bottom:

| # | Left row | Right row |
|---|---|---|
| 1 | EN | GPIO23 |
| 2 | GPIO36 (VP) | GPIO22 |
| 3 | GPIO39 (VN) | GPIO1 (TX0) |
| 4 | GPIO34 | GPIO3 (RX0) |
| 5 | GPIO35 | GPIO21 |
| 6 | GPIO32 | GPIO19 |
| 7 | GPIO33 | GPIO18 |
| 8 | GPIO25 | GPIO5 |
| 9 | GPIO26 | GPIO17 |
| 10 | GPIO27 | GPIO16 |
| 11 | GPIO14 | GPIO4 |
| 12 | GPIO12 | GPIO2 |
| 13 | GPIO13 | GPIO15 |
| 14 | GND | GND |
| 15 | VIN (5 V) | 3V3 |

Every GPIO in the firmware's map ([firmware README](../firmware/README.md#hardware)) is on these pins: e-paper
18, 23, 5, 19, 25, 4; RDM6300 27 (and 14, the unused TX); relay 26; buttons 32 and 33; current sensor 34;
sounder 13.

## E-paper display: WeAct Studio 2.13" (250 × 122)

Black-and-white or black-white-red; the two have the same board.
Source: `reference/modules/WeAct-2.13in-epaper-drawing.webp` (WeAct's dimensioned drawing, front view).

| | | |
|---|---|---|
| Board outline | 72.00 × 30.00 mm, corners R 1.5 mm | drawing |
| Mounting holes | 4, at the corners of a 66.40 × 24.40 mm rectangle, centred on the board (so 2.80 mm in from each edge) | drawing |
| Mounting hole diameter | about 3 mm (pad about 5 mm across) | scaled: measure |
| Glass | about 59 × 29 mm, starting 3.60 mm from the left-hand holes' centres | drawing (the 3.60), scaled (the size) |
| Notch | the right-hand edge is cut back about 3.6 mm between the two right-hand holes, where the panel's ribbon folds round | scaled |
| Thickness | not given | measure |

**Header:** not fitted: a right-angle surface-mount connector on the 8-way pads instead (below). The header's
holes are 2 × 4, 2.54 mm pitch, at the left-hand end of the board (the end away from the notch), centred top to
bottom. Columns about 1.9 and 4.5 mm in from the left-hand edge (scaled). Pins 1 and 2 at the top:

| Pin | | Pin | | ESP32 |
|---|---|---|---|---|
| 1 | BUSY | 2 | RES | 4 and 25 |
| 3 | D/C | 4 | CS | 19 and 5 |
| 5 | SCL | 6 | SDA | 18 and 23 |
| 7 | GND | 8 | VCC | |

The board also has pads for an 8-way surface-mount connector (same signals, BUSY to VCC) beside the header, on
the underside, and that's what is fitted: a right-angle connector, its plug's fly leads heading towards the notch
end. With the plug in it's 5.6 along the board × 15.1 across it × 3.6 below the board (measured), about 20 to 25.6
from the header end and centred across the board (where its pads are, scaled from the drawing). Nothing else is
below the board.

**Supply** 3.3 to 5 V; **logic** 3.3 V, so it connects straight to the ESP32. The **4-line / 3-line SPI**
selector on the board must be at 4-line: the firmware uses the D/C pin.

## Power supply: SM-PLG06A, 5 V

An isolated mains-to-5 V module, made to solder straight onto a PCB: a flyback converter (AP8012) with
optocoupler and TL431 feedback, a Y capacitor across the isolation, and on its input a fuse, a varistor (560 V),
an inrush thermistor (NTC 5D-7), a common-mode choke and a bridge rectifier. The schematic in the reference folder
is drawn for the 15 V version; the 5 V one differs in its output divider (R5, R6). Its rated output current isn't
on the drawing: check the label or the seller's listing (the name suggests 6 W, which would be 1.2 A at 5 V).
Sources: `reference/modules/SM-PLG06A-drawing.jpg` (the maker's dimensioned drawing), `SM-PLG06A-schematic.jpg`,
`SM-PLG06A-photo.webp`.

On the board it stands on four single 2.54 mm header pins, soldered into both boards, their plastic (2.5 mm) between
them: the module has parts underneath, up to 1.6 mm, all over but round its mounting holes. The example measured
16.6 mm overall from a flat surface, parts underneath included: 13.4 mm of parts above its board, not the
drawing's 15. The skeleton's deck is 0.7 mm above it, so measure each module before fitting it.

Tolerances (drawing): ±0.2 mm on the pins' positions, ±0.5 mm on everything else.

| | | |
|---|---|---|
| Board outline | 51 × 23.8 mm, 1.6 mm thick | drawing |
| Components | up to 15 mm above the board (±0.5); the example to hand: 13.4 above and 1.6 below, 16.6 overall | drawing; measured |
| Pins | 2.5 mm below the board (±0.5); holes for them 1.0 mm, pads 1.8 mm | drawing |
| Overall height | 18.5 mm at most | drawing |
| Mounting holes | 4 × ⌀3.2 mm: 45.2 mm apart along the board (2.9 mm in from each end), 17.4 mm apart across it (3.3 mm from the top edge, 3.1 mm from the bottom) | drawing |

**Pins**, seen from above with the AC end on the left, as in the drawing. All four are 2 mm in from their end
of the board, so the AC and output pins are 47 mm apart:

| Pin | From the top edge | |
|---|---|---|
| AC L | 9.46 mm | the AC pins are 5.08 mm apart |
| AC N | 14.54 mm | |
| +V (5 V) | 8.16 mm | the output pins are 7.62 mm apart |
| GND (0 V) | 15.78 mm | |

Along the board, from the AC end: the mains components, the EMI choke, the transformer, the low-voltage parts.
Everything at the AC end, and the pins AC L and N, are at mains potential; only the output end is safe to touch.

**On the base PCB:** the module has its own fuse (F1), but a fuse of our own on the base PCB, in the line
before the module, may be needed to meet local regulations on isolation distances. Mains copper (the supply
in, the fuse, the module's AC pins, the relay's contacts and the load out) has to be kept the isolation
distance away from everything at 5 V and below. See [Still to decide](README.md#still-to-decide).

## Relays: Songle SRD (10 A) and SLA (30 A)

Either can switch the machine; which one depends on the machine's current. Both are SPDT (form C). The SLA is the
common "T90" type, the same as Rayex's L90 (KiCad has a footprint for that). Sources:
`reference/datasheets/relay-10a.pdf` (SRD) and `relay-30a.pdf` (SLA). Footprints and symbols: see
[`kicad/README.md`](kicad/README.md#which-symbol-and-footprint-for-each-part).

| | SRD | SLA |
|---|---|---|
| Contacts | 7, 10 or 15 A at 250 VAC (15 A NO only) | 16, 20 or 30 A at 250 VAC |
| Body | 19.2 × 15.6 × 15.8 mm (max) | 27.6 × 32 × 20.4 mm (max), stepped outline |
| Pins | 5: COM, NC, NO, 2 coil. Holes ⌀1.3 | 6: COM (two pins), NC, NO, 2 coil. Holes ⌀2.0 (power), ⌀1.0 (coil) |
| Pin pitch | contacts 12 apart; coil pins 12 apart, 12.2 from the contacts; COM 2 beyond the coil pins | NC–NO 7.6; COM 2.5 from NO, 17.8 across; coil pins 10.2 apart, 15.2 below NO |
| Coil, 5 V | 71 mA (0.36 W) or 89 mA (0.45 W), 70 or 55 Ω | 185 mA (0.9 W), 27 Ω |
| Coil to contacts | 1500 VAC for a minute | 2000 VAC for a minute |
| Pick-up / drop-out | 75% / 10% of rated coil voltage | the same |

Both coils need a transistor to drive them (and a diode across the coil): an ESP32 pin gives a few
milliamps. With 5 V coils, the SLA takes 185 mA of the power supply's output.

The relays' own pinouts set how close coil and contact copper come: on the SRD the coil pads are 3.5 mm from
COM, edge to edge; on the SLA 2.9 mm. Neither relay's coil-to-contact insulation (1500 or 2000 VAC) is enough on
its own for reinforced insulation between mains and anything a person can touch, such as the push buttons.
That is part of [the isolation question](README.md#still-to-decide).

## Current transformer: ZMCT103C

The transformer on the machine's supply ([`current_sensor/`](current_sensor/README.md)): Zeming ZMCT103C, 1000:1,
5 A rated, linear to 15 A with a 50 Ω burden; isolation 4500 V. The wire being measured goes through its hole.
Source: `reference/datasheets/current-xformer.pdf`. KiCad has its symbol and footprint
([`kicad/README.md`](kicad/README.md#which-symbol-and-footprint-for-each-part)).

| | | |
|---|---|---|
| Body | 18.2 wide (across the pins) × 10.2 deep (along the hole) × 19.2 high, round-topped | datasheet |
| Hole | ⌀5, its centre 10 above the board | datasheet |
| Feet | 1.2 high, at the ends | datasheet (their width scaled) |
| Pins | 2, round, ⌀0.9, 11.8 apart, centred in the depth; longer than 3 mm | datasheet |

Pin 1 is the dot: current entering the hole from the P1 side gives current out of pin 1. The current sensor
rectifies, so which way round it goes doesn't matter.

## Push buttons: 12 mm, panel mount

The Stop and Fault buttons, one red and one blue (the same but for the colour): a momentary push button with a domed plunger, through a ⌀12 hole, held by a nut on
an M12 × 0.75 thread. Wired with fly leads soldered to its tabs, so nothing of it reaches the PCB.
Source: `reference/datasheets/button.webp` (a dimensioned drawing; no maker's name).

| | | |
|---|---|---|
| Mounting hole | ⌀12 for the thread, by the drawing. But under the bezel is a shoulder, ⌀13.9 and 0.85 long, round with a flat, that locates the button in the panel: the panel's hole is that shape (`button_hole_2d()`), 0.15 clear all round | the shoulder scaled from the drawing; its flat isn't drawn, so where it is (6.45 from the centre) is a guess: measure it |
| Overall length | 18, not counting the tabs | drawing |
| In front of the panel | 8.1: the bezel ⌀17.5 (5.5), sitting on the panel, and the plunger's dome ⌀11.8 (2.6) | drawing |
| Behind the panel's face | 9.9: the shoulder, in the panel; a washer ⌀15.3, 1.4 thick, and the nut against the panel's back; the thread, then the body in two steps (⌀9.3, ⌀8.5) | drawing; the diameters and the washer scaled |
| Tabs | 2, 3.6 long, 2.8 × 0.5, 4.6 apart, each with a hole for the wire | drawing |
| Nut | about 15 across the flats, 2 thick | scaled |

In a lid 1.5 thick, the button needs 12 mm under the lid's underside to the ends of its tabs, plus room for
the leads if they hang down.

## RFID reader: RDM6300, and its antenna

125 kHz EM4100 reader, 5 V, under 50 mA, TTL serial at 9600 baud; reads at 20 to 50 mm. Its antenna is a flat
coil on a fly lead, which plugs onto the module's P2. Source: `reference/modules/rdm6300.jpg` (the maker's
sketch, photos of both sides, and a table of the pins), and measurements of a module.

Component side up, P1 at the top:

| | | |
|---|---|---|
| Board | 38.6 × 18.2 (the maker says 38.5 × 19); 9 high with its headers | measured |
| Headers | on the back, pins down; every pin on the 0.1" grid | measured |
| P1 | 5 pins along the top edge, pin 1 at the right: TX, RX, -, GND, +5V. Pin 1 2.3 from the right-hand edge, 1.4 from the top | measured |
| P3 | 3 pins along the bottom edge, pin 1 at the right, under P1's pin 1 (2.3 from the right-hand edge): LED, +5V, GND | measured |
| P2 | 2 pins along the bottom edge at the left: ANT1, ANT2. Pin 1 13 pitches (33.02) left of P1's pin 1: 3.28 from the left-hand edge (measured 3.4) | measured, on the grid |
| Rows | P1's to P2's and P3's, 6 pitches (15.24; measured 15.2) | measured, on the grid |
| Antenna | 46.2 × 35.0 outside, 43.5 × 31.5 inside, 2.5 thick; inside corners radius about 2.5 (outside ones assumed 4); its leads leave it about half way along one long side. The maker says 46 × 32 × 3 | measured |
| Antenna's plug | JST-style 2-pin housing, 7.2 along the pins × 5.7 across, its holes 2.5 from one long side; 8 long, reaching 2 past the pins' tips; its wires need 1.5 more to turn | measured |

The module's TX is 5 V logic: the ESP32's GPIO27 needs a divider or level shifter (see the firmware README).

**The antenna's plug, and sockets.** Pushed onto P2 from below, the plug and its wires' bend need 9.5 below the
header's plastic. Soldered flat on its own headers, the module's plastic is on the PCB, so that would be 9.5 below
the PCB's top: with the PCB 2.5 above the box's floor, 5.4 mm too much. Two ways round that: raise
the PCB, so that its underside is at least 9.5 − 1.6 + 0.5 = 8.4 above the floor (the layout does this, with
the module soldered); or put the module on female sockets, 8.5 tall like the ESP32's, so P2's plastic is 8.5 above
the PCB and the plug ends 0.5 above it, its wires turning down into the cut-out (then the module is 12.6 tall).

## Lever terminal blocks: PCT-225, 5 way

For the wiring to the machine: an in-line splicing block. Each of its five poles has a cable hole and a lever at
both ends, and joins a wire from one end to a wire from the other. 0.08 to 2.5 mm² (4.0 mm² stranded), marked on
it. Source: `reference/modules/5way-lever-terminal.webp` (a photo) and measurements.

| | | |
|---|---|---|
| Overall | 29.2 across the poles × 40.0 along the wires × 14.8 high | measured |
| Cable holes | 5 at each end, 5.0 apart, their centres 3.0 above the base; about ⌀4.2 | measured (diameter scaled) |
| Top | a band about 8 wide across the middle at full height; rounded down to about 8.5 high at the end faces | scaled |
| Levers | 5 at each end, about 3.2 wide, lying in the top; pivoted by the middle band, lifted at the end. Lifted to 90°, they reach about 27 above the base | scaled |
