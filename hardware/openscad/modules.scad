// The ready-made modules, as rough models for arranging them: outlines, heights and pins, not detail.
// The dimensions and where they came from are in ../modules.md. "Assumed" marks figures nobody has measured.
//
// Used by layout.scad through `use <modules.scad>`. On its own it shows each module.

$fn = 32;

// The parts nobody has modelled, as an envelope up to the module's height: see-through, unless the caller sets
// $solid_envelopes = true (layout.scad does, to check for collisions).
module envelope() {
    if (is_undef($solid_envelopes) || !$solid_envelopes) %children();
    else children();
}

// --- ESP32 dev board, 30 pin, USB-C -----------------------------------------------------------------------
// Origin: the centre of the underside of its PCB. Parts on top (+Z), pins below. The USB socket is at the -Y
// end, the antenna at the +Y end.

function esp32_pcb() = [28.5, 51.8];  // measured
function esp32_height() = 7;  // PCB and the parts on top, without the pins (measured)
function esp32_pin_length() = 13 - 7;  // below the PCB (measured: 13 overall)
function esp32_pcb_t() = 1.6;  // assumed
function esp32_row_spacing() = 25.4;  // measured
// Pin 1 of each row is 6.75 mm from the antenna end (measured): the rows are offset towards that end.
function esp32_pin1_from_end() = 6.75;
function esp32_pins() = [for (side = [-1, 1], i = [0:14])
    [side * esp32_row_spacing() / 2, esp32_pcb()[1] / 2 - esp32_pin1_from_end() - i * 2.54]];
function esp32_usb_overhang() = 1.4;  // measured

module esp32_devkit() {
    color("#202020") linear_extrude(esp32_pcb_t()) offset(1) square(esp32_pcb() - [2, 2], center = true);
    // the WROOM module's shield, flush with the antenna end (antenna 6 mm beyond the shield)
    color("silver") translate([-18 / 2, esp32_pcb()[1] / 2 - 25.5, esp32_pcb_t()]) cube([18, 19.5, 3.1]);
    color("#303030") translate([-18 / 2, esp32_pcb()[1] / 2 - 6, esp32_pcb_t()]) cube([18, 6, 0.8]);
    // the USB-C socket, in the middle of the end, overhanging it (its size assumed: a typical USB-C socket)
    color("silver") translate([-9 / 2, -esp32_pcb()[1] / 2 - esp32_usb_overhang(), esp32_pcb_t()]) cube([9, 7.5, 3.2]);
    // everything else on top, as a ghost up to the measured height
    envelope() translate([0, 0, esp32_pcb_t()]) linear_extrude(esp32_height() - esp32_pcb_t())
        square(esp32_pcb() - [1, 1], center = true);
    // pins: a plastic spacer 2.5 mm, then the pins
    for (p = esp32_pins()) translate([p[0], p[1], 0]) {
        color("#101010") translate([-1.27, -1.27, -2.5]) cube([2.54, 2.54, 2.5]);
        color("gold") translate([-0.32, -0.32, -esp32_pin_length()]) cube([0.64, 0.64, esp32_pin_length()]);
    }
}

// --- E-paper display: WeAct Studio 2.13" ------------------------------------------------------------------
// Origin: the centre of the underside of its PCB. The glass on top (+Z). The header's holes are at the -X end, but
// no header is fitted: a right-angle surface-mount connector on the underside instead, on the 8-way pads beside
// them, its plug and fly leads heading towards the ribbon's notch at the +X end.

function epaper_pcb() = [72, 30];  // drawing
function epaper_pcb_t() = 1.2;  // assumed
function epaper_holes() = [for (x = [-1, 1], y = [-1, 1]) [x * 66.4 / 2, y * 24.4 / 2]];  // drawing
function epaper_hole_d() = 3;  // scaled
function epaper_glass() = [59.2, 29.2, 1.0];  // centred (drawing: 3.6 from the holes); size scaled
// The connector on the underside, with its plug in: 5.6 along the board x 15.1 across it, 3.6 deep (measured);
// from 20.0 to 25.6 from the header end of the board, centred across it (where its pads are: scaled from the drawing).
function epaper_conn() = [5.6, 15.1, 3.6];
function epaper_conn_x() = -36 + 20.0;  // its end nearer the header
function epaper_leads() = 12;  // the fly leads' run from the plug towards the notch, before they turn away (a guess)
// The panel's active area (GoodDisplay GDEY0213B74, the 2.13" 250 x 122 panel): from the panel's specification.
// Where it sits on the glass isn't on WeAct's drawing: assumed centred.
function epaper_active() = [48.55, 23.71];

module epaper_outline() {
    difference() {
        offset(1.5) square(epaper_pcb() - [3, 3], center = true);
        for (h = epaper_holes()) translate(h) circle(d = epaper_hole_d(), $fn = 32);
        // the notch where the panel's ribbon folds round (scaled)
        polygon([[36.1, -10.3], [32.4, -7.4], [32.4, 7.4], [36.1, 10.3]]);
    }
}

module epaper_weact213() {
    color("#1e6b3a") linear_extrude(epaper_pcb_t()) epaper_outline();
    color("#e8e8e0") translate([-epaper_glass()[0] / 2, -epaper_glass()[1] / 2, epaper_pcb_t()]) cube(epaper_glass());
    color("#9a9a90") translate([-epaper_active()[0] / 2, -epaper_active()[1] / 2, epaper_pcb_t() + epaper_glass()[2]])
        cube([epaper_active()[0], epaper_active()[1], 0.02]);
    c = epaper_conn();
    color("#f0ead8") translate([epaper_conn_x(), -c[1] / 2, -c[2]]) cube([c[0], c[1], c[2] + 0.01]);
    envelope() translate([epaper_conn_x() + c[0], -4, -c[2] + 0.6]) cube([epaper_leads(), 8, 2]);  // the leads
}

// --- Power supply: SM-PLG06A, 5 V -------------------------------------------------------------------------
// Origin: the centre of the underside of its PCB. Parts on top, parts and pins below. The AC end is at -X, the
// output at +X; +Y is the drawing's top edge (the side +V is nearer). All from the maker's drawing except the
// parts, whose positions and sizes are scaled from it, and the heights, measured: 16.6 overall, parts below
// included (the drawing has 15 above the board). It stands on single 2.54 mm header pins, their plastic (2.5)
// between it and our board, as the ESP32 and the RFID reader do.

function psu_pcb() = [51, 23.8];
function psu_pcb_t() = 1.6;
function psu_height() = 13.4;  // parts, above the PCB (measured: 16.6 overall, less the board and the parts below)
function psu_under() = 1.6;  // parts, below the PCB (measured), all over it but round the mounting holes
function psu_under_keepout() = psu_hole_d() / 2 + 1.5;  // round each mounting hole: no parts below
function psu_spacer() = 2.5;  // the headers' plastic, between our board and its
function psu_pin_below() = 3;  // the header pins below the plastic: their short end, down through our board
function psu_holes() = [for (x = [-1, 1], y = [23.8 / 2 - 3.3, -23.8 / 2 + 3.1]) [x * 45.2 / 2, y]];
function psu_hole_d() = 3.2;
// [x, y, name]: 2 mm in from the ends, measured from the top edge
function psu_pins() = [
    [-51 / 2 + 2, 23.8 / 2 - 9.46, "L"], [-51 / 2 + 2, 23.8 / 2 - 14.54, "N"],
    [51 / 2 - 2, 23.8 / 2 - 8.16, "+5V"], [51 / 2 - 2, 23.8 / 2 - 15.78, "0V"],
];
function psu_pin_d() = 1.0;  // the hole for it: the pin itself is thinner

module psu_sm_plg06a() {
    x0 = -psu_pcb()[0] / 2;
    y1 = psu_pcb()[1] / 2;
    color("#1f7a3a") linear_extrude(psu_pcb_t()) difference() {
        square(psu_pcb(), center = true);
        for (h = psu_holes()) translate(h) circle(d = psu_hole_d(), $fn = 32);
    }
    translate([0, 0, psu_pcb_t()]) {
        // the common-mode choke (scaled)
        color("#252525") translate([x0 + 6.6, y1 - 11, 0]) cube([15.4, 9.5, 13]);
        // the transformer (scaled)
        color("#e8d23a") translate([x0 + 23, -y1 + 0.5, 0]) cube([13.5, 14.5, psu_height()]);
        // the electrolytics: the mains one at the AC end, the two output ones at the other (scaled)
        color("#555566") for (c = [[x0 + 11, -y1 + 5, 8], [x0 + 40.5, y1 - 4.5, 8], [x0 + 41, -y1 + 4, 8]])
            translate([c[0], c[1], 0]) cylinder(d = c[2], h = psu_height());
        // the rest, as a ghost up to the drawing's height
        envelope() linear_extrude(psu_height()) square(psu_pcb() - [1, 1], center = true);
    }
    // the parts below, as a ghost, but for round the mounting holes
    envelope() translate([0, 0, -psu_under()]) linear_extrude(psu_under()) difference() {
        square(psu_pcb() - [1, 1], center = true);
        for (h = psu_holes()) translate(h) circle(r = psu_under_keepout(), $fn = 32);
    }
    // the header pins: the plastic under its board, the pins down through ours
    for (p = psu_pins()) translate([p[0], p[1], 0]) {
        color("#101010") translate([-1.27, -1.27, -psu_spacer()]) cube([2.54, 2.54, psu_spacer()]);
        color("gold") translate([-0.32, -0.32, -psu_spacer() - psu_pin_below()]) cube([0.64, 0.64, psu_pin_below() + psu_spacer() + psu_pcb_t()]);
    }
}

// --- Current transformer: ZMCT103C ------------------------------------------------------------------------
// Origin: pin 1, as KiCad's Transformer_THT:Transformer_Zeming_ZMCT103C; pin 2 along +X. z = 0 is the top of the
// board it stands on. The wire it measures goes through the hole, along Y. (reference/datasheets/current-xformer.pdf)

function ct_pins() = [[0, 0], [11.8, 0]];  // pin 1 is the dot: current entering on the P1 side
function ct_body() = [18.2, 10.2, 19.2];  // across the pins, front to back (the hole's axis), height
function ct_body_x() = [-3.2, 15.0];  // the body's ends, from pin 1
function ct_hole() = [5.9, 10, 5];  // centre (x, height) and diameter of the hole for the wire
function ct_foot_h() = 1.2;

module ct_zmct103c() {
    x0 = ct_body_x()[0]; w = ct_body()[0]; d = ct_body()[1]; h = ct_body()[2]; r = w / 2;
    color("#2a2a2a") difference() {
        union() {
            for (x = [x0, x0 + w - 1.6]) translate([x, -d / 2, 0]) cube([1.6, d, ct_foot_h() + 0.01]);  // feet (scaled width)
            intersection() {
                union() {
                    translate([x0, -d / 2, ct_foot_h()]) cube([w, d, h - r - ct_foot_h()]);
                    translate([x0 + r, d / 2, h - r]) rotate([90, 0, 0]) cylinder(r = r, h = d, $fn = 64);
                }
                translate([x0, -d, ct_foot_h()]) cube([w, 2 * d, h]);
            }
        }
        translate([ct_hole()[0], d, ct_hole()[1]]) rotate([90, 0, 0]) cylinder(d = ct_hole()[2], h = 2 * d, $fn = 48);
    }
    color("silver") for (p = ct_pins()) translate([p[0], p[1], -3.5]) cylinder(d = 0.9, h = 3.5 + ct_foot_h(), $fn = 16);
}

// --- Relays --------------------------------------------------------------------------------------------------
// Both with their origin at pin 1 (COM) of their KiCad footprint, but with Y up (KiCad's Y is down). z = 0 is the
// top of the board. Sizes are the datasheets' maximums.

// Songle SRD (10 A): as KiCad's Relay_SPDT_SANYOU_SRD_Series_Form_C. (reference/datasheets/relay-10a.pdf)
function srd_pins() = [[0, 0, "COM"], [1.95, 5.95, "coil"], [1.95, -6.05, "coil"], [14.2, 6, "NC"], [14.15, -6.05, "NO"]];
function srd_body() = [[-1.6, -7.8], [17.6, 7.8]];  // 19.2 x 15.6: COM 1.6 from one end, the contacts 3.4 from the other
function srd_height() = 15.8;

module relay_srd() {
    b = srd_body();
    color("#2456a8") translate([b[0][0], b[0][1], 0]) cube([b[1][0] - b[0][0], b[1][1] - b[0][1], srd_height()]);
    color("silver") for (p = srd_pins()) translate([p[0] - 0.25, p[1] - 0.5, -3]) cube([0.5, 1.0, 3.01]);
}

// Songle SLA (30 A, the T90 type): as machine-node:Relay_SPDT_Songle_SLA_Form_C. (reference/datasheets/relay-30a.pdf)
function sla_pins() = [[0, 0, "COM"], [8.9, -15.2, "COM"], [17.8, 2.5, "NO"], [17.8, 10.1, "NC"],
                       [3.8, -12.7, "coil"], [14.0, -12.7, "coil"]];
function sla_outline() = [[-4.4, 12.8], [23.2, 12.8], [23.2, 0.1], [18.0, 0.1], [18.0, -19.2], [-1.8, -19.2], [-1.8, -5.0], [-4.4, -5.0]];
function sla_height() = 20.4;

module relay_sla() {
    color("#2456a8") linear_extrude(sla_height()) polygon(sla_outline());
    color("silver") for (p = sla_pins())
        if (p[2] == "coil") translate([p[0], p[1], -3.2]) cylinder(d = 0.8, h = 3.21, $fn = 12);
        else translate([p[0] - 0.4, p[1] - 0.8, -3.2]) cube([0.8, 1.6, 3.21]);
}

// Either relay in the overlapped footprint, machine-node:Relay_SPDT_Songle_SLA_or_SRD_Overlapped. Origin: the
// footprint's (the SLA's pin 1). fit: "SLA", "SRD", or "both" (the SRD as a ghost, to see how they overlap).
function overlap_srd_at() = [0.2, -7.0];  // the SRD's pin 1, turned 90 degrees
module relays_overlapped(fit = "SLA") {
    if (fit == "SLA" || fit == "both") relay_sla();
    if (fit == "SRD") translate(overlap_srd_at()) rotate([0, 0, 90]) relay_srd();
    if (fit == "both") %translate(overlap_srd_at()) rotate([0, 0, 90]) relay_srd();
}
// Every pin of both relays, in the footprint's coordinates (Y up), to check against the footprint.
function overlap_pins() = concat(
    [for (p = sla_pins()) ["SLA", p[2], p[0], p[1]]],
    [for (p = srd_pins()) ["SRD", p[2], overlap_srd_at()[0] - p[1], overlap_srd_at()[1] + p[0]]]
);

// --- Push button: 12 mm, panel mount ------------------------------------------------------------------------
// The Stop and Fault buttons. Origin: the centre of the mounting hole on the panel's front face; +Z out of the panel
// (where it's pressed), -Z behind it. (reference/datasheets/button.webp; the front-to-back sizes from the drawing,
// the rest scaled from it.) Wired with fly leads soldered to the tabs, so nothing reaches the PCB.

function button_hole_d() = 12;  // the drawing's mounting hole: the thread's. The panel's hole is the shoulder's (below)
// The shoulder under the bezel locates the button in the panel's hole: round with a flat, so it can't turn.
// [diameter, centre to the flat, length]. Diameter and length scaled from the drawing (13.9, 0.85); the flat
// isn't drawn, so where it is is a guess: measure it.
function button_shoulder() = [13.9, 6.45, 0.85];
function button_washer() = [15.3, 1.4];  // behind the panel, under the nut: diameter, thickness (scaled)
function button_bezel_d() = 17.5;  // (drawing)
function button_front() = 5.5 + 2.6;  // in front of the panel: the bezel, sitting on it, and the plunger's dome (drawing)
function button_behind() = 18 - button_front();  // behind the panel's front face, to the end of the body (drawing: 18 overall)
function button_tab_length() = 3.6;  // (drawing)
function button_tab_x() = 4.6 / 2;  // the tabs, either side of the centre (drawing)
function button_nut() = [15, 2.0];  // across the flats (scaled), thickness (scaled)

// The panel's hole: the shoulder's shape, with clearance all round. Its flat towards +X.
module button_hole_2d(clearance = 0.15) {
    s = button_shoulder();
    intersection() {
        circle(d = s[0] + 2 * clearance, $fn = 64);
        translate([-s[0], -s[0]]) square([s[0] + s[1] + clearance, 2 * s[0]]);
    }
}

// panel: its thickness (where the washer and nut go). lead_room: room left below the tabs for the soldered leads,
// as an envelope. cap: the plunger's colour (the buttons are the same but for that: one red, one blue).
// The shoulder's flat is towards +X, as the hole's.
module push_button(panel = 1.5, lead_room = 0, cap = "#c42a2a") {
    // in front of the panel: the bezel (rounded at the front), sitting on the panel, and the plunger's dome
    color("#202020") hull() {
        cylinder(d = button_bezel_d(), h = 3.3, $fn = 64);
        translate([0, 0, 5.49]) cylinder(d = 14.3, h = 0.01, $fn = 64);
    }
    color(cap) intersection() {
        translate([0, 0, button_front() - 8]) sphere(r = 8, $fn = 64);  // a cap 11.8 across and 2.6 high
        translate([0, 0, 5.5]) cylinder(d = 11.8, h = 3, $fn = 64);
    }
    // in the panel's hole: the shoulder
    color("#202020") translate([0, 0, -button_shoulder()[2]]) linear_extrude(button_shoulder()[2] + 0.01) button_hole_2d(0);
    // behind: the thread, the washer and nut against the back of the panel, the body in two steps, the tabs
    color("#b8b8b0") translate([0, 0, -7.0]) cylinder(d = 12, h = 7.0 - button_shoulder()[2] + 0.01, $fn = 48);
    color("#3a3a3a") translate([0, 0, -panel - button_washer()[1]]) cylinder(d = button_washer()[0], h = button_washer()[1], $fn = 48);
    color("#9a9a92") translate([0, 0, -panel - button_washer()[1] - button_nut()[1]]) rotate([0, 0, 30])  // flats towards +-X
        cylinder(d = button_nut()[0] / cos(30), h = button_nut()[1], $fn = 6);
    color("#202020") {
        translate([0, 0, -8.5]) cylinder(d = 9.3, h = 1.51, $fn = 48);
        translate([0, 0, -button_behind()]) cylinder(d = 8.5, h = button_behind() - 8.5 + 0.01, $fn = 48);
    }
    color("silver") for (s = [-1, 1])
        translate([s * button_tab_x() - 0.25, -1.4, -button_behind() - button_tab_length()]) difference() {
            cube([0.5, 2.8, button_tab_length() + 0.01]);
            translate([-1, 0.65, 0.7]) cube([2.5, 1.5, 1.0]);  // the hole for the wire (scaled)
        }
    if (lead_room > 0)
        envelope() translate([-4, -3, -button_behind() - button_tab_length() - lead_room]) cube([8, 6, button_tab_length() + lead_room]);
}

// --- RFID reader: RDM6300, and its antenna ------------------------------------------------------------------
// The module: origin P1's pin 1, as machine-node:RFID_RDM6300, with Y up. Component side up, its headers' pins
// down through the board it's soldered to; z = 0 is that board's top. (Measured on a module; the pins are on the
// 0.1" grid. reference/modules/rdm6300.jpg has the maker's sketch and photos.)

function rdm_board() = [38.6, 18.2];  // measured
function rdm_board_x() = [-36.3, 2.3];  // the board's ends, from P1's pin 1
function rdm_board_y() = [-16.8, 1.4];  // its edges
function rdm_rows() = 6 * 2.54;  // P1's row to P2's and P3's (measured 15.2)
function rdm_p1() = [for (k = [0:4]) [-k * 2.54, 0]];  // TX, RX, -, GND, +5V
function rdm_p3() = [for (j = [0:2]) [-j * 2.54, -rdm_rows()]];  // LED, +5V, GND
function rdm_p2() = [for (k = [0:1]) [-13 * 2.54 + k * 2.54, -rdm_rows()]];  // ANT1, ANT2: 13 pitches from P1's pin 1
function rdm_p2_centre() = (rdm_p2()[0] + rdm_p2()[1]) / 2;
function rdm_spacer() = 2.5;  // the headers' plastic, between our board and the module's
function rdm_parts_h() = 2.5;  // the parts on top (scaled)
function rdm_pin_below() = 6;  // the pins below the plastic (a standard header)

module rdm6300() {
    t = 1.6;
    color("#1f7a3a") translate([rdm_board_x()[0], rdm_board_y()[0], rdm_spacer()])
        cube([rdm_board()[0], rdm_board()[1], t]);
    envelope() translate([rdm_board_x()[0] + 0.5, rdm_board_y()[0] + 0.5, rdm_spacer() + t])
        cube([rdm_board()[0] - 1, rdm_board()[1] - 1, rdm_parts_h()]);
    for (p = concat(rdm_p1(), rdm_p3(), rdm_p2())) translate([p[0], p[1], 0]) {
        color("#101010") translate([-1.27, -1.27, 0]) cube([2.54, 2.54, rdm_spacer()]);
        color("gold") translate([-0.32, -0.32, -rdm_pin_below()]) cube([0.64, 0.64, rdm_pin_below() + rdm_spacer()]);
    }
}

// The cut-out in the PCB under P2, as in the footprint: the plug (7.2 x 5.7, its holes off-centre, either way round)
// with 0.5 clearance, corners radius 0.5.
module rdm_cutout_2d() {
    c = rdm_p2_centre(); w = rdm_plug()[0] + 1; h = 2 * (max(rdm_plug_holes(), rdm_plug()[1] - rdm_plug_holes()) + 0.5);
    translate(c) offset(0.5) square([w - 1, h - 1], center = true);
}

// The module on female sockets (P1's and P3's pins plugged into them), its header plastic h above the board:
// with h = 8.5, the antenna lead's plug on P2 ends just above the board. z = 0 is the board's top.
// h = 0: soldered straight to the board on its own headers. plug: the antenna lead's plug on P2 (false: its leads
// soldered to P2 instead).
module rdm6300_on_sockets(h = 8.5, plug = true) {
    if (h > 0) color("#151515") for (row = [rdm_p1(), rdm_p3()])
        translate([row[len(row) - 1][0] - 1.27, row[0][1] - 1.27, 0]) cube([len(row) * 2.54, 2.54, h]);
    translate([0, 0, h]) { rdm6300(); if (plug) rdm_antenna_plug(); }
}

// The antenna lead's plug, pushed onto P2 from below, its top against the header's plastic (z = 0): a JST-style
// 2-pin housing, 7.2 along the pins and 5.7 across, its holes 2.5 from one long side (here the side towards the
// module's edge), 8 long: 2 past the pins' tips (measured). Room below it for the wires to turn (1.5).
function rdm_plug() = [7.2, 5.7, 8];
function rdm_plug_holes() = 2.5;
module rdm_antenna_plug(wire_room = 1.5) {
    c = rdm_p2_centre(); w = rdm_plug();
    color("#e8e2d0") translate([c[0] - w[0] / 2, c[1] - rdm_plug_holes(), -w[2]]) cube(w);
    envelope() translate([c[0] - 2.5, c[1] - 1, -w[2] - wire_room]) cube([5, 2, wire_room]);
}

// The antenna: a flat coil, 46.2 x 35.0 outside, 43.5 x 31.5 inside, 2.5 thick (measured). Origin: its centre,
// at its back face; it lies flat, to go under the lid. Its inside corners' radius is about 2.5 (measured), the
// outside ones' assumed 4. Its leads leave it about half way along one long side (measured).
function rdm_antenna() = [46.2, 35.0, 2.5];
function rdm_antenna_inner() = [43.5, 31.5];
function rdm_antenna_inner_r() = 2.5;
function rdm_antenna_outer_r() = 4;  // assumed
// Its outline, and the outline of its open middle.
module rdm_antenna_outer_2d() { a = rdm_antenna(); r = rdm_antenna_outer_r(); offset(r) square([a[0] - 2 * r, a[1] - 2 * r], center = true); }
module rdm_antenna_inner_2d() {
    i = rdm_antenna_inner(); r = rdm_antenna_inner_r();
    offset(r) square([i[0] - 2 * r, i[1] - 2 * r], center = true);
}
module rdm_antenna() {
    a = rdm_antenna();
    color("#c8402a") linear_extrude(a[2]) difference() { rdm_antenna_outer_2d(); rdm_antenna_inner_2d(); }
}

// --- Lever terminal block: PCT-225, 5 way, in line ---------------------------------------------------------
// Five poles, each with a cable hole and a lever at both ends: a wire from each end, joined. For the wiring to the
// machine. Origin: the centre of its base; X across the poles, Y along the wires, Z up. Overall size and the holes'
// pitch and height measured; the rest scaled from a photo (reference/modules/5way-lever-terminal.webp).

function lever_block() = [29.2, 40.0, 14.8];  // measured
function lever_block_pitch() = 5.0;  // between the poles' holes (measured)
function lever_block_hole_z() = 3.0;  // the holes' centres, above the base (measured)
function lever_block_hole_d() = 4.2;  // (scaled: room for 4 mm2 wire)
function lever_block_hole_depth() = 12;  // how far a wire goes in (scaled)
function lever_block_poles() = [for (i = [0:4]) (i - 2) * lever_block_pitch()];
function lever_block_band() = 8;  // the raised band across the middle (scaled)
function lever_block_end_z() = 8.5;  // the top of the end faces, where the rounded top comes down to (scaled)
function lever_block_lever_w() = 3.2;  // (scaled)
function lever_block_pivot() = [lever_block_band() / 2 + 0.5, 11.5];  // y from the middle, z (scaled)
function lever_colours() = ["#c8282a", "#f07a3a", "#f2cf2a", "#2f9a48", "#3a9ee6"];

// The side profile (Y, Z): flat on top round the middle, rounded down to the end faces.
module lever_block_profile() {
    b = lever_block(); r = b[2] - lever_block_end_z();
    hull() {
        translate([-b[1] / 2, 0]) square([b[1], lever_block_end_z()]);
        for (s = [-1, 1]) translate([s * (b[1] / 2 - r), lever_block_end_z()]) circle(r = r, $fn = 48);
    }
}
module lever_block_extrude(w) {
    rotate([90, 0, 90]) linear_extrude(w, center = true) lever_block_profile();
}
// The levers of one end (s = 1: +Y end, s = -1: -Y end), as the top 1.6 of the profile, in their lanes.
module lever_block_levers(s, angle = 0) {
    pv = lever_block_pivot(); b = lever_block();
    for (i = [0:4]) color(lever_colours()[i])
        translate([0, s * pv[0], pv[1]]) rotate([s * angle, 0, 0]) translate([0, -s * pv[0], -pv[1]])
            render() intersection() {  // render(): keeps the preview's CSG small
                difference() {
                    translate([lever_block_poles()[i], 0, 0]) lever_block_extrude(lever_block_lever_w());
                    translate([lever_block_poles()[i], 0, -1.6]) lever_block_extrude(lever_block_lever_w() + 1);
                }
                translate([-b[0] / 2, s > 0 ? pv[0] - 0.5 : -b[1] / 2 + 0.3, 0]) cube([b[0], b[1] / 2 - pv[0] + 0.2, b[2] + 1]);
            }
}

// lever_angle: how far the levers are lifted (0 closed; about 90 to put a wire in).
module lever_block(lever_angle = 0) {
    b = lever_block(); pv = lever_block_pivot();
    color("#c9c9c4") render() difference() {  // render(): keeps the preview's CSG small
        intersection() {
            lever_block_extrude(b[0]);
            translate([0, 0, b[2] / 2]) cube(b, center = true);
        }
        // the levers' lanes, either side of the band
        for (s = [-1, 1], x = lever_block_poles())
            translate([x, 0, 0]) intersection() {
                difference() {  // the top 1.6 of the profile, a little wider than a lever
                    translate([0, 0, 0.01]) lever_block_extrude(lever_block_lever_w() + 0.4);
                    translate([0, 0, -1.6]) lever_block_extrude(lever_block_lever_w() + 2);
                }
                translate([-5, s > 0 ? pv[0] - 0.5 : -b[1] / 2 - 1, 0]) cube([10, b[1] / 2 - pv[0] + 1.5, b[2] + 2]);
            }
        // the cable holes, at both ends
        for (s = [-1, 1], x = lever_block_poles())
            translate([x, s * (b[1] / 2 + 1), lever_block_hole_z()]) rotate([90, 0, 0])
                cylinder(d = lever_block_hole_d(), h = 2 * (lever_block_hole_depth() + 1), center = true, $fn = 32);
    }
    for (s = [-1, 1]) lever_block_levers(s, lever_angle);
}

esp32_devkit();
translate([50, 0, 0]) epaper_weact213();
translate([0, 50, 0]) psu_sm_plg06a();
translate([70, 60, 0]) ct_zmct103c();
translate([0, -45, 0]) relays_overlapped("both");
translate([60, -40, 0]) push_button(1.5, 3);
translate([110, 0, 0]) { rdm6300(); rdm_antenna_plug(); }
translate([110, 50, 0]) rdm_antenna();
translate([160, 0, 0]) lever_block();
translate([160, 55, 0]) lever_block(90);
