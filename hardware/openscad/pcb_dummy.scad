// A stand-in for the populated PCB, to print for a trial fit in the skeleton and the box: the board (1.6 thick,
// with the RFID reader's plug's cut-out), the parts that are soldered to it as rough envelopes of their outsides,
// and holes, a little oversized, for the parts to be fitted to it for the trial: the ESP32, the RFID reader, the
// power supply (its pins and the holes the frame's nubs locate it by), the relay and the CT.
//
// From the KiCad board, by way of pcb_holes.scad (../kicad/tools/export_scad.py): the pads' places and drills,
// and the footprints' courtyards. The parts' heights are typical ones for their packages (below). Prints board
// side down, no supports: out/pcb_dummy.stl.
//
// In the box's coordinates, its underside at z = 0 (in the box it's at z 11.9).

use <layout.scad>
include <pcb_holes.scad>

fitted = ["U1", "U2", "PS1", "K1", "T1"];   // holes only, for the real parts
hole_extra = 0.4;     // on the holes' diameters, over the drills (printed holes come out small)
tails = false;        // the other through-hole parts' lead tails under the board (they need supports to print)

pcb = L_pcb(); t = pcb[3];

// [footprint name starts with, height above the board]: the SMD parts' bodies, to the courtyard's extent
smd_h = [
    ["C_0603", 0.9], ["R_0603", 0.6], ["LED_0603", 0.8], ["R_0805", 0.6], ["LED_0805", 1.0], ["C_1206", 1.6],
    ["D_SMA", 2.3], ["D_SOD-123F", 1.1], ["SOT-23", 1.2], ["SOIC-8", 1.75],
];
header_h = [2.5, 8.5];    // a pin header's plastic, and its pins' tops (6 above it)
wire = [4.4, 5];          // a mains wire soldered in: its insulation's diameter, and a stub of it standing up
fuse = [3.0, 10];         // the axial fuse's body: diameter, length (lying on the board, its leads bent down)

function starts(s, p) = len(s) >= len(p) && [for (i = [0 : len(p) - 1]) s[i]] == [for (i = [0 : len(p) - 1]) p[i]];
function in(x, list) = len([for (l = list) if (l == x) 1]) > 0;
function smd_height(n) = let(m = [for (h = smd_h) if (starts(n, h[0])) h[1]]) len(m) ? m[0] : undef;
function pads_of(ref) = [for (p = pcb_tht()) if (p[0] == ref) p];

module board() {
    difference() {
        translate([0, 0, -pcb[2]]) pcb();
        for (p = pcb_tht()) if (in(p[0], fitted))
            translate([p[1], p[2], -1]) cylinder(d = p[4] + hole_extra, h = t + 2, $fn = 24);
        for (h = pcb_npth()) translate([h[0], h[1], -1]) cylinder(d = h[2] + hole_extra, h = t + 2, $fn = 32);
    }
}

module part(q) {
    ref = q[0]; name = q[1]; x = [q[3], q[4]]; y = [q[5], q[6]];
    h = smd_height(name);
    if (h != undef) {
        translate([x[0], y[0], t]) cube([x[1] - x[0], y[1] - y[0], h]);
    } else if (starts(name, "PinHeader")) {
        // the plastic to the courtyard less its margin, the pins as a wall 1 thick along the row
        p = pads_of(ref); a = p[0]; b = p[len(p) - 1];
        translate([x[0] + 0.25, y[0] + 0.25, t]) cube([x[1] - x[0] - 0.5, y[1] - y[0] - 0.5, header_h[0]]);
        hull() for (e = [a, b]) translate([e[1] - 0.5, e[2] - 0.5, t]) cube([1, 1, header_h[1]]);
    } else if (starts(name, "SolderWire")) {
        p = pads_of(ref)[0];
        translate([p[1], p[2], t]) cylinder(d = wire[0], h = wire[1], $fn = 32);
    } else if (starts(name, "Fuse_Axial")) {
        p = pads_of(ref); a = [p[0][1], p[0][2]]; b = [p[1][1], p[1][2]]; m = (a + b) / 2;
        u = (b - a) / norm(b - a); ang = atan2(u[1], u[0]);
        // the body, filled in under it down to the board (nothing goes there, and it prints without supports)
        translate([m[0], m[1], t]) rotate([0, 0, ang]) hull() {
            translate([-fuse[1] / 2, 0, fuse[0] / 2]) rotate([0, 90, 0]) cylinder(d = fuse[0], h = fuse[1], $fn = 32);
            translate([-fuse[1] / 2, -fuse[0] / 2, 0]) cube([fuse[1], fuse[0], 0.01]);
        }
        // its leads: along from the body's ends and down into the pads
        for (e = [a, b]) let(s = e == a ? 1 : -1) hull() {
            translate([e[0], e[1], t]) cylinder(d = 0.8, h = fuse[0] / 2 + 0.4, $fn = 12);
            translate([m[0] - s * u[0] * fuse[1] / 2, m[1] - s * u[1] * fuse[1] / 2, t + fuse[0] / 2 - 0.4])
                cylinder(d = 0.8, h = 0.8, $fn = 12);
        }
    } else {
        echo(str("WARNING: no shape for ", ref, " (", name, "): left out"));
    }
}

// (one union: with lazy union on, the loops' items would be left as separate, overlapping solids)
union() {
    board();
    translate([0, 0, -0.01]) for (q = pcb_parts()) if (!in(q[0], fitted)) part(q);   // (into the board, to join it)
    if (tails) for (p = pcb_tht()) if (!in(p[0], fitted))
        translate([p[1], p[2], -2.5]) cylinder(d = p[3], h = 2.5 + 0.01, $fn = 16);
}
