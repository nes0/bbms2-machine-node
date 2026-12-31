---
title: "RFID machine node: installation guide"
subtitle: "Draft"
---

# RFID machine node: installation guide

**Draft.** How to fit a built and tested reader (see the [assembly guide](assembly.md)) to a machine. The reader
goes into the machine's supply lead: the supply comes in, and only goes on to the machine while someone is tapped
in.

Anything marked **(to confirm)** is a first guess, to check on the first installation.

## Before you start

> **This is mains wiring.** It must be done, or checked and tested afterwards, by someone competent to do it. Unplug
> the machine before you start, and keep the plug where you can see it. If the machine is wired in rather than
> plugged in, isolate it at its supply, lock it off, and prove it dead with a voltage tester.

**Is the machine suitable?** The reader's relay switches up to **10 A**. Check the machine's rating plate:

- It must draw no more than 10 A, including when its motor starts.
- Use a plug fuse no bigger than 10 A, even if the machine's own plug had a 13 A fuse.
- Plug the reader into an RCD-protected socket.

**Mains colours** are UK colours throughout:

| Colour | Wire |
|---|---|
| brown | live (L) |
| blue | neutral (N) |
| green/yellow | earth (E) |

### Tools and parts

- Drill and bits, screwdriver, wire strippers set for the cable's cores, a sharp knife, an awl.
- A voltage tester, and a portable appliance tester (or a multifunction tester).
- Two screws, No. 8 or M4 pan head with washers, and fixings to suit the surface.
- **If the reader has its own lead to a wall plug:** a 3-core 1.5 mm² flexible cable (3183Y, about 8.4 mm across),
  a 13 A plug with a 10 A fuse, and an M20 nylon cable gland with a thin locknut. The box has room for a locknut 24 mm
  across the flats.
- A cable clip or P-clip for each cable, to take any pull off it.

## 1. Choose the place

The reader has to be easy to tap and to read: the operator taps in, reads the screen, and may press Stop.

![Where to put it](img/i-location.svg)

- **Beside the machine's controls**, at hand height, on a rigid panel or frame member. Alternatively, on the wall or
  the bench next to where the operator stands.
- **Not in the work area**, where swarf, coolant, dust or offcuts land. Not low down by the floor, where it gets
  kicked. Not on anything that moves or shakes hard.
- **Within reach of the cables**, without stretching them.
- **Cables leaving downwards** if you can. The cable entries are on the box's front and right-hand end, so mount it
  with those facing down or sideways, never up. Water then runs off the cables rather than into the box.
- **Behind the panel:** before drilling a machine's panel, check what's behind it: wiring, hoses, moving parts.

## 2. Fix the box

The box has a lug at each end. Screw through the slot in each lug.

![The box's fixing lugs](img/i-mounting.svg)

Don't screw it through its floor. The frame inside would have to come out, with the board and its wiring.

## 3. Open the cable entries

The box's entries are sealed with rubber membranes. Open only the ones you need, and leave the rest sealed.

![Which entries to use](img/i-entries.svg)

| Cable | Entry |
|---|---|
| The reader's own lead to the wall plug | the front's large entry second from the right, **with a cable gland** |
| The machine's cable | the front's small entry at the right; or, if that suits the cable's run better, the right-hand end's small entry at the front |

If the machine is wired from a fused spur rather than a plug, the supply cable comes in the same way as the
machine's: through a membrane, clipped outside.

### 3.1 A gland for the supply lead

The gland grips the lead so a pull on it can't reach the wiring.

1. Push the membrane insert out of the entry.
2. Inside, the moulded rib beside the entry is in the way of the gland's locknut. Pare it back with a sharp knife or
   flush cutters until the locknut sits flat against the wall.
3. Fit the gland, its locknut inside. Tighten it.
4. Pass the lead through, so its outer sheath ends 10 mm or so inside the box. Tighten the dome nut until it grips
   the sheath.

![A cable gland](img/i-gland.svg)

### 3.2 A membrane for the machine's cable

The membrane seals round the cable, but it doesn't hold it. Nothing may pull on it.

1. Pierce the membrane's centre with an awl, or cut a small cross. The hole should be **much smaller than the
   cable**, so the membrane stretches and hugs it.
2. Push the cable through, so its outer sheath is at least 10 mm inside the box.
3. Outside, clip the cable to the machine or the wall within about 100 mm of the box. Leave it a little slack
   between the clip and the box. The clip takes any pull, not the membrane.

![A cable through a membrane](img/i-membrane.svg)

## 4. Prepare the cables

1. If the machine's lead is being cut to put the reader in it, cut it where the reader is going, leaving each end
   long enough to reach the box's entries.
2. Strip the outer sheath back far enough for the cores to reach the lever block's ends inside the box, but no
   further **(to confirm: lengths)**.
3. Cut the brown and blue cores to length, and leave the green/yellow about 20 mm longer. If the cable is ever
   pulled, the earth is the last to come out.
4. Strip each core 11 mm. Don't tin the ends with solder: tinned ends creep, and work loose in a lever terminal.

![Preparing a cable](img/i-cable-prep.svg)

## 5. Connect at the lever block

1. Open the flap. It's hinged on its left side.
2. Lift the lever block out of its recess. The board's four wires stay connected, and they're long enough to bring
   the block up to where you can work on it.
3. Connect each wire into its pole and end, as the table and picture show.
4. Press the block back into its recess, levers facing the right-hand end, red lever at the bottom.

![The lever block: the supply's and the machine's wires](img/i-lever-block.svg)

| Lever | Front end | Back end |
|---|---|---|
| red | (L in, from the board) | **supply L: brown** |
| orange | (L out, from the board) | **machine L: brown** |
| yellow | **supply earth: green/yellow** | **machine earth: green/yellow** |
| green | **supply N: blue** | (N in, from the board) |
| blue | **machine N: blue** | (N out, from the board) |

"Supply" is the cable to the wall plug. "Machine" is the cable to the machine.

**Getting it wrong:**

- **Supply L and machine L swapped:** the reader gets no power, and stays dark.
- **Supply N and machine N swapped:** no harm done.
- **A live wire in a neutral pole:** the relay would switch the neutral, and the machine would stay live when it's
  off. That's why the test at the end checks it.

For each wire: lift the lever, push the wire in until its insulation meets the block, close the lever, and tug it.

![Using a lever terminal](img/i-lever-insert.svg)

## 6. Dress the wires

- Inside the box, run each cable's cores straight to the block. Keep them clear of the box's rim, and away from the
  ESP32 at the left-hand end.
- Nothing may lie across the lid's rim, or under the flap.

## 7. Close it up

1. **The flap:** swing it down over the lever block. Its cup fits round the block's top. Check that no wire is under
   its edge.

   ![Closing the flap](img/i-flap.svg)

2. **The lid:** fold the button leads in beside the lever block, and lower the lid on, with its buttons at the
   front-right corner over the lever block. It should go on without pressing. If it won't, take it off and find
   what's in the way: a wire on the rim, the flap not shut, a light pipe out of its slot.
3. Tighten the lid's screws evenly.

![What to check before the lid goes on](img/i-lid-check.svg)

## 8. Test and hand over

The relay is open whenever the reader is unpowered or nobody is tapped in. So a test from the plug alone only
reaches as far as the reader.

1. **Earth continuity:** from the plug's earth pin to the machine's exposed metal. It should be well under 1 Ω on
   a short lead.
2. **Insulation:** with the reader unplugged, test L and N together against earth at 500 V. It should be above
   1 MΩ. Test the machine's side separately, from the machine's lead at the lever block, or before the reader went
   in.
3. **Polarity:** at the socket, with a socket tester. Then plug in, and with nobody tapped in, check with a voltage
   tester that the machine is dead.
4. **Function:** tap in. The machine runs, and the reader's current reading in BBMS rises. Press Stop: it stops.
5. **Label:** a PAT label on the plug, and the reader's name on the box.
6. **BBMS:** check the reader shows as this machine, with its threshold set (the admin sets it while watching the
   reader's live current).

## To confirm on the first installation

- **How much outer sheath to strip** (4), so the cores reach the block without spare looping round.
- **Whether the field wires reach the block's back end** comfortably, past the block's side (5).
- **The lid's fixing**: the guide assumes screws.
