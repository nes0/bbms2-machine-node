---
title: "RFID machine node: assembly guide"
subtitle: "Draft"
---

# RFID machine node: assembly guide

**Draft.** This guide takes a board that arrives with its small surface-mount parts already fitted, and turns it
into a working reader in its box, tested and ready to install. It's written for volunteers who have soldered before
but haven't built one of these. Fitting a finished reader to a machine is in the
[installation guide](installation.md).

Anything marked **(to confirm)** is a first guess that should be checked on the first build. These points are
collected at the end, in [To confirm on the first build](#to-confirm-on-the-first-build).

## Before you start

### How the pictures work

The pictures are line drawings. **Orange** is what the step is about. Black and grey are there to show you where
you are.

The board and the box are always drawn **from above, with the front at the bottom**:

- **Front** is the edge nearest the display and the lid's moulded triangle.
- **Back** is the edge where the ESP32's antenna and the current transformer stick out.
- **Left end** is where the ESP32 is.
- **Right end** is where the mains wiring and the lever block are.

![The board from above, every part named](img/a-board-overview.svg)

### Safety

- **This reader is mains powered.** The right-hand end of the board, the power supply's AC end, the relay's
  contacts, the fuse and the four thick wires all carry mains voltage when it's plugged in. Never plug it into the
  mains with the lid off. All testing with the lid off is done from a USB cable, at 5 V.
- Solder in a ventilated place, or with a fume extractor. Wash your hands after handling solder.
- Wear safety glasses when trimming leads: the offcuts fly.

### Tools

- Temperature-controlled soldering iron, with a fine tip for the pins and a larger chisel tip for the mains
  wires. Solder: 0.7 mm or 1 mm flux-cored.
- Flush cutters, wire strippers set for 1.5 mm² and for thin wire, small pliers.
- A crimp tool for Dupont-style 2.54 mm terminals.
- Heat gun, or a hot-air tool, for heat shrink.
- A small engineer's square, or the header jig if there is one.
- A pin vice with a 1.8 mm drill.
- A multimeter.
- Isopropyl alcohol and a brush, for cleaning off flux.
- A computer with a USB-C data cable, and with this repository and [uv](https://docs.astral.sh/uv/) installed.

### Parts for one reader

| Qty | Part | Notes |
|---|---|---|
| 1 | Board, with its surface-mount parts fitted | from the order |
| 1 | ESP32 dev board, 30 pin, USB-C | |
| 2 | Female socket strip, 1 × 15, 2.54 mm, 8.5 mm high | for the ESP32 |
| 1 | 8-way pin header, 2.54 mm | J4, the display |
| 3 | 2-way pin header, 2.54 mm | J5, J6, J7 |
| 1 | RDM6300 RFID reader, with its antenna | comes with its own pin headers fitted |
| 1 | Relay, SRD-05VDC-SL-C | |
| 1 | Power supply, SM-PLG06A 5 V | |
| 4 | Single pin header pins, cut from a strip (2.5 mm plastic) | the power supply stands on them |
| 1 | Fuse, F1.6A 250 V, ceramic, 10 × 3 mm, axial leads | F1 |
| 1 | Current transformer, ZMCT103C | T1 |
| about 0.3 m | Flexible wire, 1.5 mm², brown | J1 and J3 **(to confirm: size)** |
| about 0.3 m | Flexible wire, 1.5 mm², blue | J2 and J8 |
| 1 | 5-way lever terminal block, PCT-225 | |
| 2 | 12 mm push buttons, one red, one blue | with their nuts and washers |
| 1 | Piezo disc, 27 mm, with wires | the sounder |
| 1 | E-paper display, WeAct 2.13", with its loom | its loom already has single Dupont sockets |
| 3 | Dupont 1 × 2 housings and 6 crimp sockets | buttons and sounder |
| | Thin stranded wire, two colours | button leads |
| | Heat shrink, about 3 mm | button tabs |
| 1 | Printed lower frame, deck and flap | `../openscad/skeleton.scad` |
| 2 | Light pipes, laser cut from 3 mm acrylic | `../openscad/light_pipes.scad` |
| 36 mm | 1.75 mm filament | the hinge pin |
| 1 | Polycarbonate lens and TPU edge seal | the display window |
| 1 | Junction box, Spelsberg i16-L | |
| | Glue for the piezo, adhesive for the antenna | see those steps |

## 1. Load the firmware

Do this first, with the ESP32 board on its own. It's easier to sort out a USB problem before the board is buried
in the box.

![The ESP32 board on the computer's USB](img/a-flash-usb.svg)

1. **Get the files.** You need `ESP32_GENERIC-20251209-v1.27.0.bin`, from micropython.org, in `firmware/micropython/`.
   You also need this reader's own settings and certificate:

   - `firmware/data/config.json` has the Wi-Fi details and the reader's API key. Copy `config.example.json` and
     fill it in, using the key from the reader's page in the BBMS admin.
   - `firmware/data/ca.der` is the certificate BBMS's connection is checked against.

   Ask whoever runs BBMS for the key and the certificate. **Never commit `config.json`**: it holds the reader's
   key.
2. **Plug in the ESP32.** Use a cable that carries data: many USB-C cables only charge. On Linux the board appears
   as `/dev/ttyUSB0`. Check with `ls /dev/ttyUSB*` before and after plugging it in. Windows and macOS may need the
   driver for the board's USB chip (a CH340, usually).
3. **Erase it, then write MicroPython**, from the `firmware` folder:

   ```
   uvx esptool --chip esp32 --port /dev/ttyUSB0 erase-flash
   uvx esptool --chip esp32 --port /dev/ttyUSB0 --baud 460800 write-flash -z 0x1000 micropython/ESP32_GENERIC-20251209-v1.27.0.bin
   ```

   If it stops at `Connecting...`, hold the **BOOT** button down until the dots stop, then let go.
4. **Copy the reader's program and settings**, also from the `firmware` folder:

   ```
   uv run deploy_app.py
   ```

   It compiles the program, then lists each file as `uploaded:`. The last two are `data/config.json` and
   `data/ca.der`. If either says `not here, so not uploaded`, it's missing from `firmware/data/`. The script uses
   `/dev/ttyUSB0`; for another port, change `PORT` near the end of `deploy_app.py` **(to confirm: give it a
   command-line option)**.
5. **Watch it start** (optional):

   ```
   uv run --with pyserial python -m serial.tools.miniterm /dev/ttyUSB0 115200
   ```

   Press **EN** to restart it. It logs four lines that begin `memory` as it starts. With nothing else connected it
   can't do much more, so the real check comes in [Test](#8-test). Press Ctrl+] to leave.
6. **Label it.** Put a small label with the reader's name on the USB end of the board, away from the antenna end.
   Keep it with its own `config.json`: each reader's key is different.

## 2. Fit the through-hole parts

The parts go on lowest first, so the board sits flat on the bench while you solder. Pin headers come first, because
they have to stand square to the board.

![The order the parts go on](img/a-tht-order.svg)

**For every part:** put it in from the top (the side with the white labels), turn the board over, and solder from
underneath. Solder one pin first, check the part is flat and square, then solder the rest. Trim the leads to 1 to
1.5 mm after soldering: the board stands only 8 mm above the frame's floor, and nothing may poke down further.

![Good and bad solder joints](img/a-solder-joints.svg)

### 2.1 Pin headers J4 to J7

The display's 8-way header J4, and the 2-way headers J5 (Stop), J6 (Fault) and J7 (sounder), all at the front left.
Short ends go through the board; long pins point up.

![Where the pin headers go](img/a-headers.svg)

The plugs need the pins square to the board. Use the jig if there is one. Otherwise turn the board over with the
headers in, so their plastic rests on the bench, and hold each with a little Blu Tack.

![Checking a header is square](img/a-header-square.svg)

### 2.2 The ESP32's sockets

Two 15-way female sockets, one each side of the RFID reader's place. They have to be parallel and exactly 25.4 mm
apart, or the ESP32 won't plug in. The easy way is to plug the ESP32 into both sockets, put the sockets into the
board with the ESP32 still in them, and solder them like that. Then take the ESP32 out again: the RFID reader goes
in between the sockets next.

![The ESP32's socket rows](img/a-esp32-sockets.svg)

### 2.3 Fuse F1

An F1.6A ceramic fuse. It lies flat along the power supply's front edge, either way round. It's soldered in for
good: it only blows if the power supply has failed.

![Bending the fuse's leads](img/a-fuse-bend.svg)

![Where the fuse goes](img/a-fuse.svg)

> **Mains.** F1 carries mains voltage. Make both joints full and shiny, and trim the leads short.

### 2.4 The RFID reader, U2

The RDM6300 comes with its own pin headers fitted, their plastic on the underside. It's soldered straight onto the
board on those headers, its parts facing up, between the ESP32's socket rows.

It goes in only one way round: **its 2-pin antenna socket (P2) must sit over the board's rectangular cut-out**, so
that the antenna's plug can be pushed on from underneath later. Check that before soldering.

![Where the RFID reader goes](img/a-rdm6300.svg)

![The RFID reader from the side](img/a-rdm6300-side.svg)

### 2.5 Relay K1

The relay's five pins only fit one way. Push it down flat onto the board and solder it. The two large pins at the
right carry the machine's current: use the larger tip and plenty of solder.

![Where the relay goes](img/a-relay.svg)

### 2.6 Power supply PS1

The power supply stands 2.5 mm above the board on four single header pins. Its parts underneath need the gap.

1. Push the four pins into the board's four PS1 holes, **short ends down**, plastic on the board.
2. Lower the power supply over their long ends, its AC end (marked L and N) towards the board's right-hand end.
   It should sit level on the four bits of plastic.
3. Solder the four pins on top of the power supply's board. Turn the board over and solder them underneath ours.
4. Trim the pins' ends on top of the power supply.

![Where the power supply goes](img/a-psu.svg)

![The power supply on its pins](img/a-psu-pins.svg)

> **To confirm:** the lower frame has four posts with nubs that go up through the board's holes into the power
> supply's corner holes. The frame's notes say to fit the power supply *after* the board is in the frame. Check on
> the first build that a board with the power supply already fitted still drops into the frame. If it doesn't,
> the nubs need shortening.

> **To confirm:** if the power supply arrives with its own pins fitted, find out whether they can come out, or
> whether the header pins can still be used.

### 2.7 The mains wires J1, J2, J3 and J8

Four 1.5 mm² flexible wires, cut to length and soldered into the large pads at the right-hand end. Their other ends
go into the lever block (see [2.9](#29-the-board-side-of-the-lever-block)).

| Pad | What | Colour | Length **(to confirm)** |
|---|---|---|---|
| J1 | L in | brown | 100 mm |
| J3 | L out | brown, marked at both ends | 100 mm |
| J2 | N in | blue | 100 mm |
| J8 | N out | blue | 140 mm: it goes through the current transformer |

The lengths leave room to lift the lever block out of its recess when the reader is installed. Measure the first
reader's and correct the table.

![Preparing a mains wire](img/a-wire-prep.svg)

Push each wire's stripped end in from the top, insulation down to the board, and solder it from underneath with the
large tip. The solder should flow right through the hole. Check that no stray strand has escaped.

![The four mains wires](img/a-mains-wires.svg)

### 2.8 Current transformer T1

**Thread J8's wire through the transformer's hole first**, from the front, then solder the transformer's two pins.
It goes either way round. Its secondary measures the current in this one wire, the machine's neutral.

![The current transformer, J8's wire through it](img/a-ct.svg)

### 2.9 The board side of the lever block

The lever block joins the board's four wires to the wires from the wall plug and the machine. Each of its five
poles joins one wire at its front end to one wire at its back end. The board's wires go in now; the others go in
when the reader is installed.

Lift each lever, push the wire in until its insulation meets the block, and close the lever. Tug each one.

![The lever block: the board's wires](img/a-lever-block.svg)

| Lever | Front end | Back end |
|---|---|---|
| red | **L in, from J1** | supply L (at installation) |
| orange | **L out, from J3** | machine L (at installation) |
| yellow | supply earth (at installation) | machine earth (at installation) |
| green | supply N (at installation) | **N in, from J2** |
| blue | machine N (at installation) | **N out, from J8** |

Each board wire goes into the end nearest its pad. The live poles are together at the bottom (red and orange), the
earth in the middle (yellow), and the neutrals together at the top (green and blue).

### 2.10 Check and clean

- Look over every joint underneath, with a magnifier. Look for bridges between pins, and for joints that haven't
  flowed.
- Check every lead is trimmed to 1.5 mm or less.
- Clean off the flux with isopropyl alcohol, especially round the mains pads and the current sensor at the back.
- With the meter on resistance, check that +5V to GND isn't a short. The power supply's own pins make an easy
  place to measure.

## 3. Make up the leads

### 3.1 Crimping

The buttons and the sounder plug into J5, J6 and J7 with Dupont-style crimp sockets in 2-way housings.

![Crimping a Dupont socket](img/a-crimp.svg)

### 3.2 The buttons

Each button gets a pair of thin wires, about 200 mm long **(to confirm)**: long enough to set the lid down beside
the box with the buttons still plugged in.

![Wiring a button](img/a-button-wiring.svg)

Label the plugs **STOP** (red button) and **FAULT** (blue button). Either way round is fine.

### 3.3 The sounder

The piezo disc comes with its wires. Trim them to about 80 mm **(to confirm)** and crimp a 2-way plug on. Either way
round is fine.

![The sounder](img/a-piezo.svg)

### 3.4 The display

Nothing to make: its loom already ends in single Dupont sockets, which plug onto J4 one by one in colour order
(see [6.5](#65-the-displays-plugs)).

## 4. Prepare the lid

![The lid from outside](img/a-lid-plan.svg)

### 4.1 The display's lens and seal

1. Peel the protective film off both sides of the lens. Handle it by its edges from now on.
2. Fit the TPU seal round the lens's edge.
3. From inside the lid, push the lens and seal into the display window until the seal's lip stops against the lid.
4. Check from outside that the lens sits flush, with no gap round it.

The display's glass sits only about 0.8 mm below the inside of the lid. The seal's lip must be thinner than that, or
it will press on the display.

![The lens and seal, in section](img/a-lens-seal.svg)

### 4.2 The buttons

The red Stop button goes in the front hole, the blue Fault button behind it.

1. Take the nut and washer off. Push the button in from outside.
2. Turn it until the flat on its shoulder drops into the flat of the hole. The flats are towards the lid's
   right-hand end. The button then sits down flush and can't turn.
3. From inside, fit the washer and then the nut. Tighten it by hand, then a quarter turn more with a spanner. The
   lid is plastic: don't overdo it.

![Fitting a button](img/a-button-lid.svg)

## 5. Prepare the deck

The flap is hinged to the deck by a pin made from 1.75 mm filament, through nine knuckles. The printed holes come
out tight, so clear them with a drill first.

![The hinge](img/a-hinge.svg)

## 6. Put it together

![The parts, in the order they go in](img/a-exploded.svg)

The frame is built up outside the box, and goes into it last. The antenna is the last thing fitted to it: its lead
has to be laid in the channel under the frame and pulled tight, and anything left hanging stops the frame going all
the way into the box.

### 6.1 The sounder into the frame

Glue the sounder by its rim only, so it can flex, into the round recess in the lower frame's front wall **(to
confirm: which glue)**. It faces outwards, towards the box's front entry second from the left. Lead its wires up
through the opening above the recess. Let the glue set before going on: it can't be reached once the board is in.

![The sounder going into the frame](img/p1-sounder.svg)

### 6.2 The board into the frame

The lever block comes with the board, hanging on its four wires. Hold it out of the way while the board goes in:
front edge first, in under the lip along the frame's front, then lower the back edge and press it down past the
three clips until they click.

Then press the lever block into its recess at the right-hand end: levers facing the end wall, the red lever at the
bottom, its wires coming out of its ends on the board's side.

![The board going into the frame, the lever block hanging on its wires](img/p2-board.svg)

![The board's front edge under the lip, its back edge past the clips](img/a-pcb-drop.svg)

### 6.3 The plugs, and the ESP32

With the lid beside the frame:

- The sounder's plug onto J7.
- The Stop plug (red button) onto J5 and the Fault plug (blue button) onto J6.
- The ESP32 into its sockets, **antenna end towards the back**, USB socket towards the front. Check that every pin
  has gone into a socket: none hanging off either end.

![The plugs and the ESP32](img/p3-plugs.svg)

![The ESP32's way round](img/a-esp32-plug.svg)

### 6.4 The display into the deck

The deck has its flap hinged on already (5). Put the display on the deck's tray, glass up, its four corner holes over
the four nubs, and press it down: the nubs hold it. **Don't glue it.**

![The display going into the deck](img/p4-display.svg)

### 6.5 The display's plugs

Hold the deck, with the display in it, just above the frame, and plug the display's eight wires onto J4 one at a
time, by colour. The colour codes are printed on the board beside the pins.

![The display's wires onto J4](img/p5-display-plugs.svg)

![J4's pins and the display's wire colours](img/a-j4-colours.svg)

**Now do the [USB test](#82-test-it-on-usb) (8.2)**, while the ESP32's USB socket can still be reached: the deck
covers it.

### 6.6 The deck onto the frame

Press the deck down onto its six pegs, evenly, the flap open. Lay the display's wires so the deck doesn't pinch them.
Then drop the two light pipes into their slots in the deck: the lid's holes take their tops.

![The deck going onto the frame](img/p6-deck.svg)

### 6.7 The antenna

Drop the antenna's coil over the wall round its place at the back left, with its lead at the back. Fix it with a few
dots of adhesive on the coil **(to confirm: which adhesive)**. Let its lead drop down behind the frame.

![The antenna going onto the deck](img/p7-antenna.svg)

![The deck from above: where the adhesive goes](img/a-deck-top.svg)

### 6.8 The antenna's lead

From underneath the frame:

1. Take the lead down behind the frame, between the back wall's two left-hand bosses, and through the slot in the
   frame's ring at the back.
2. Lay it along the channel under the frame, and pull it tight.
3. Push its plug up onto the RFID reader's P2, through the cut-out in the board. It goes either way round.
4. Tuck the spare length in between the board and the frame's bottom rails. **Nothing may hang below the frame**:
   a loose lead stops the frame going all the way into the box.

![The antenna's lead, seen from underneath](img/p8-antenna-lead.svg)

![The antenna's plug onto P2, through the cut-out](img/a-rdm6300-side.svg)

### 6.9 Into the box

Lower the frame straight into the box, the lever block's end to the box's right-hand end. The frame isn't fixed:
it's held by its fit at the corners, and should go all the way down without forcing. Keep the mains wires clear as
it goes in. Then swing the flap down over the lever block. The lid holds it closed.

![The frame going into the box](img/p9-into-box.svg)

The lid goes on now if the reader is being tested on the mains (8.3). Otherwise it goes on at installation. Either
way, see [the installation guide's last step](installation.md#7-close-it-up) for putting it on without trapping a
wire.

## 7. A word on the wiring

Before testing, look over the whole thing once more:

- No wire runs across the box's rim.
- The mains wires are clear of the ESP32, the display's loom and the button leads.
- The antenna lead isn't pinched under the frame.

## 8. Test

### 8.1 Checks without power

With the meter:

- **+5V to GND**: not a short.
- **L in to L out**, at the lever block: open. The relay is off.
- **Earth**: the green pole joins its two ends.

### 8.2 Test it on USB

USB powers everything but the mains side: the ESP32, the display, the RFID reader, the relay and the sounder. Do this
before the deck goes on (6.5), with the lid beside the frame and nothing connected to the lever block. The antenna
isn't fitted yet: for the tap, push its plug onto P2 from underneath just for the test, and take it off again
afterwards **(to confirm)**.

1. Plug the USB cable into the ESP32. The green power light comes on.
2. The display shows the reader starting, then its machine's screen. It needs Wi-Fi and BBMS for that.
3. Tap a fob that's allowed on this machine. The sounder beeps, the relay clicks, and the red light comes on.
4. Press **Stop**. The relay clicks off and the red light goes out.
5. Press **Fault**, then follow what the screen says.

If the display stays blank, check J4's colours. If a tap does nothing, check the antenna's plug.

### 8.3 Test it on the mains

**Only someone competent in electrical testing does this.** Do it with the lid on and screwed down, from an
RCD-protected socket, using a test lead wired into the lever block as the installation guide describes. Use a lamp
or a heater as the machine.

1. Plug in. The power light shows through its light pipe, and the reader starts.
2. Tap in. The load switches on, and the relay's light shows.
3. Watch the reader's current reading in BBMS: a 2 kW heater draws about 8.7 A.
4. Press Stop. The load switches off.
5. Unplug, and check the fuse hasn't blown.

### 8.4 Record it

| Reader | Firmware | Built by | Tested by | Date | Notes |
|---|---|---|---|---|---|
| | | | | | |

## To confirm on the first build

- **Mains wire size and lengths** (2.7). 1.5 mm² is enough for the relay's 10 A, and is easier to fold than 2.5.
  Measure the lengths that leave room to lift the block out.
- **The lever block's wires** (2.9). Check they lie well: some of the field wires reach the block's back end.
- **The USB test's tap** (8.2): plugging the antenna in just for the test, before it's fitted.
- **The power supply before the frame** (2.6). Does a board with the power supply fitted drop into the frame past
  the nubs? And can its own pins be used or removed?
- **Button and sounder lead lengths** (3.2, 3.3).
- **The glue for the sounder and the adhesive for the antenna** (6.1, 6.7). They should be removable if a part has
  to be replaced: hot-melt glue or a neutral-cure silicone, for example.
- **The hinge drill**, 1.8 mm (5). The printed hole is drawn 1.85 mm.
- **The lens seal's lip** (4.1): under 0.8 mm thick.
- **`deploy_app.py`'s port** (1): a command-line option would help anyone not on Linux.
