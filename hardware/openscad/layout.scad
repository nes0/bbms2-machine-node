// What goes where inside the junction box: the box, a placeholder for the PCB, and the modules on it.
// Change the positions below and look. Nothing here is printed; the frame will be made to fit this.
//
// Coordinates are the box's (junction_box.scad): the origin at the centre of the underside of the base,
// X along the box, Z up. Inside, the floor is at z = 3.5 and the underside of the lid at z = 36.
//
// The arrangement. Top view: "front" is -Y (the lid's triangle edge), "right" is +X.
//  - The PCB is raised: its underside at z 11.9, 8.4 above the floor, so that the RFID reader can be soldered to it and its antenna lead's plug still go onto P2 from below,
//    through a cut-out, with room under it for the plug and its wires' bend.
//  - Low voltage along the left-hand end: the ESP32 along Y on standard 8.5 mm sockets, its antenna towards the
//    back; the RFID reader (RDM6300) soldered to the PCB on its own headers, between the ESP32's socket rows, under
//    its board, along Y.
//  - The rest, right of the ESP32: the power supply across the middle, along X, its AC end at the right; the
//    relay in front of it, under the display; the current transformer behind it, its hole along Y. The mains
//    copper is all at the right.
//  - The PCB stops at x = 28. Right of it, the 5-way lever terminal block on its side, its long side along Y and
//    its levers facing right, with room to lift them; and the right-hand end clear for the mains cables.
//  - Under the lid: the display at the front left, its connector over the ESP32 (the lowest thing there); the RFID antenna at the back left,
//    over the ESP32, under the lid's label recess (where to tap); the two push buttons in a column at the right, towards the front corner.
//  - Kept clear: a cable gland in the front's right-hand large entry, with its nut and the cable leaving it; and a
//    cable coming in a short way through the right-hand end's front small entry, and the front's right-hand small
//    entry. Shown as orange ghosts, and checked like the modules.
//
// Anything that runs into the box (a wall, rib, entry insert or bump) is shown in red, with the box closed;
// modules (and the kept-clear spaces) that run into each other in magenta.
//
// The window in the lid: by default over the display's active area, with a margin. The window and the buttons'
// bezels are shown on top of the lid: orange where they cross one of the lid's recesses (the strip, the triangle,
// the label recess), red where they run off the flat of the top onto the rounded edge, or into each other.

use <junction_box.scad>
use <modules.scad>

show_lid = true;
lid_lift = 40;  // 0 to close the box
cut_away = false;  // cut away the front (-Y) half of the box
show_cavity = false;  // the space a frame can use, as a ghost
show_collisions = true;
show_lid_recesses = true;
show_overlaps = true;  // modules that run into each other, in magenta
show_keepouts = true;  // the spaces kept clear for the cable gland and cables, as ghosts

// The PCB (placeholder): centre, size, corner radius, and the height of its underside.
pcb_xy = [-14, 1];  // x from -56 to 28, y from -29 to 31 (clear of the gland's nut at the front)
pcb_size = [84, 60];
pcb_r = 1;
pcb_t = 1.6;
pcb_z = 11.9;  // 8.4 above the floor: room under the reader's antenna plug (9.5 below the PCB's top), and the frame

// The ESP32, on standard 8.5 mm female sockets: its board 1.9 above the soldered RFID reader's parts. (With the
// reader on sockets instead, rdm_socket_h = 8.5, the ESP32 needs 17: two 8.5 mm sockets stacked.)
socket_h = 8.5;
esp32_xy = [-41.75, 9.4];  // along the left-hand end, its socket rows clear of the end wall's ribs, its antenna end
                           // clear of the back wall's entry inserts
esp32_rotation = 0;  // antenna towards +Y (the back)

// The power supply, soldered flat on the PCB.
psu_rotation = 180;  // along X, its AC end towards +X (the right, with the rest of the mains)
psu_xy = [1.7, 2.0];  // across the middle, between the relay and the CT; 3.7 clear of the ESP32's board

// The relay, a Songle SRD (10 A), on KiCad's SRD footprint (origin: its pad 1, COM).
relay_rotation = 0;  // its coil end (and COM) towards -X, the low-voltage side; NO and NC towards +X
relay_xy = [-9, -19.4];  // at the front, under the display (it clears it by 4 mm); the fuse lies to its right

// The current transformer (origin: pin 1 of its footprint), its hole along Y: at the back, clear of the display.
// The machine's N wire passes through it, from J8 in front of it to the lever block.
ct_xy = [3.5, 25.6];
ct_rotation = 0;

// The RFID reader (origin: P1's pin 1 of its footprint) on sockets, between the ESP32's socket rows, along Y; and
// its antenna (centre), under the lid.
rdm_xy = [-49.95, 27.5];
rdm_rotation = 90;
rdm_socket_h = 0;  // soldered to the PCB on its own headers; 8.5: on sockets (then the ESP32 needs 17 mm sockets)
rdm_plug = true;  // the antenna lead's plug on P2; false: its leads soldered to P2
antenna_xy = [-34, 15.8];  // its back edge 0.4 clear of the back wall's entry bosses, its left edge of the end wall's:
                           // the skeleton under it is lowered in past them
antenna_z = jb_ceiling_z() - rdm_antenna()[2] - 0.05;  // against the underside of the lid

// The lever terminal block on its side: its long side along Y, its levers facing +X. lever_xy: the middle of the
// face it lies on (its base, facing -X); lever_z: the height of its lowest side (on the frame).
lever_xy = [28.1, 5.6];  // its front end clear of the gland's cable; its base 0.1 off the PCB's edge, its lever side 1.0
                         // clear of the Fault button's nut
lever_z = 5;
lever_angle = 0;  // its levers lifted (about 90 to put a wire in)

// The cable entries kept clear: [kind, the entry's centre on the inside of its wall]. "gland": a cable gland's thin
// hexagon nut (24 across the flats, 27.7 across the corners, 6 deep; a flat towards the floor, which it then clears
// by 0.75: the entries are 12.75 above it) and the cable leaving it (9 across, 15 further); "cable": a cable coming in a
// short way (9 across, 15 in). 9: a 3-core 1.5 mm2 mains cable is about 8.4 across. The gland's nut is measured
// from 2 mm in from the wall (its entry's insert comes out for it, boss and all, so the checks leave that boss
// out); a cable from the tip of its entry's boss, 3.5 in.
entry_keepouts = [["gland", [24.5, -37.5]], ["cable", [60, -20.5]], ["cable", [44.8, -37.5]]];

// The light pipes: laser cut from 3 mm acrylic, each a flat profile in an XZ plane, so it bends only in that
// plane. From its LED on the PCB (relay on, red; power, green) up beside the ESP32's board, across over it just
// under the lid (inside the RFID antenna's open middle), and up through a rectangular hole right of the lid's label
// recess. The bends are 45° faces, which reflect the light round the corner (total internal reflection). The end
// that shows is serrated, to spread the light. Held by the skeleton (a cradle under their runs, skeleton.scad); the
// lid's holes slide down over their ends.
// light_pipes.scad lays the profiles out flat for cutting.
light_pipe_ys = [23.5, 28.5];  // the pipes' planes (centre of the sheet): relay, power. The LEDs are on these lines, clear of the ESP32 antenna's keep-out (y > 29.85)
light_pipe_t = 3;              // the sheet
light_pipe_w = 3;              // the legs' width, in the profile
light_pipe_led_x = -25.7;      // the LEDs, and the rising leg's centre: 0.3 clear of the ESP32's board
light_pipe_led_gap = 1.0;      // the profile's bottom, above the PCB's top (the LEDs are 0.8 high)
light_pipe_run_z = [32, 35];   // the leg across, over the ESP32 (its top at 29), 1 under the lid
light_pipe_stem_x = -31.7;     // the end through the lid: its centre, 1 mm right of the label recess's edge (-34.7)
light_pipe_stem_w = 4;
light_pipe_proud = 0.5;        // how far the end stands above the lid
light_pipe_serration = [0.5, 0.25];  // pitch, depth: 90° teeth, each over three times the laser's 0.15 mm beam
light_pipe_hole_clearance = 0.2;  // all round the end, in the lid: cast acrylic sheet varies by ±0.2 or so

// The display, glass up, just under the lid. rotation 0: landscape, its connector's leads towards +X; 90: portrait.
epaper_xy = [-23, -21];  // as far left as it goes (0.5 from the lid's wall); its connector over the ESP32
epaper_rotation = 0;
epaper_z = jb_ceiling_z() - 0.5 - 1.2 - 1.0;  // underside of its PCB: the glass 0.5 below the lid

// The push buttons, through the lid: the centre and the plunger's colour of each (Stop, Fault); and room to leave
// below their tabs for the soldered leads, if they hang down rather than leaving sideways.
buttons = [[51.4, -28, "#c42a2a"], [51.4, -8, "#2a6ac4"]];  // towards the front-right corner, as far as they go
                                                             // (0.3 from the lid's wall); their nuts' flats to the end wall
button_lead_room = 0;

// The window in the lid: centre, size and corner radius. By default the active area plus a margin all round.
window_margin = 1.0;
window_xy = epaper_xy;
window_size = (epaper_rotation % 180 == 0 ? epaper_active() : [epaper_active()[1], epaper_active()[0]]) + 2 * [1, 1] * window_margin;
window_r = 1;

module pcb() {
    color("#2f6f3f", 0.9) translate([0, 0, pcb_z]) linear_extrude(pcb_t) difference() {
        translate(pcb_xy) offset(pcb_r) square(pcb_size - 2 * [pcb_r, pcb_r], center = true);
        translate(rdm_xy) rotate(rdm_rotation) rdm_cutout_2d();  // under the RFID reader's antenna plug
    }
}

// For other files that `use` this one (skeleton.scad): the layout's numbers, which `use` doesn't pass on.
function L_pcb() = [pcb_xy, pcb_size, pcb_z, pcb_t];
function L_psu() = [psu_xy, psu_rotation, pcb_z + pcb_t + psu_spacer()];  // [x, y], rotation, its board's underside
function L_relay() = [relay_xy, relay_rotation];
function L_ct() = [ct_xy, ct_rotation];
function L_esp32() = [esp32_xy, esp32_rotation, socket_h];
function L_rdm() = [rdm_xy, rdm_rotation];
function L_epaper() = [epaper_xy, epaper_rotation, epaper_z];
function L_antenna() = [antenna_xy, antenna_z];
function L_lever() = [lever_xy, lever_z];
function L_buttons() = buttons;
function L_pipes() = [light_pipe_ys, light_pipe_led_x, light_pipe_w, light_pipe_t, light_pipe_run_z, light_pipe_stem_x, light_pipe_stem_w];
function L_keepouts() = entry_keepouts;
// The parts, for other files' checks (solid envelopes), and all of them as shown here (the lid's parts in place).
module layout_part(i) { part(i, $solid_envelopes = true); }
module layout_contents() { contents(0); light_pipes(); buttons(0); }

// Everything that goes in the box. lift: how far the lid, and what hangs from it, is lifted.
module contents(lift = 0) {
    pcb();
    translate([esp32_xy[0], esp32_xy[1], pcb_z + pcb_t + socket_h]) rotate([0, 0, esp32_rotation]) esp32_devkit();
    translate([psu_xy[0], psu_xy[1], pcb_z + pcb_t + psu_spacer()]) rotate([0, 0, psu_rotation]) psu_sm_plg06a();
    relay();
    ct();
    rdm();
    lever();
    translate([0, 0, lift]) antenna();
    translate([epaper_xy[0], epaper_xy[1], epaper_z + lift]) rotate([0, 0, epaper_rotation]) epaper_weact213();
}

module esp32() { translate([esp32_xy[0], esp32_xy[1], pcb_z + pcb_t + socket_h]) rotate([0, 0, esp32_rotation]) esp32_devkit(); }
module psu() { translate([psu_xy[0], psu_xy[1], pcb_z + pcb_t + psu_spacer()]) rotate([0, 0, psu_rotation]) psu_sm_plg06a(); }
module relay() { translate([relay_xy[0], relay_xy[1], pcb_z + pcb_t]) rotate([0, 0, relay_rotation]) relay_srd(); }
module ct() { translate([ct_xy[0], ct_xy[1], pcb_z + pcb_t]) rotate([0, 0, ct_rotation]) ct_zmct103c(); }
module display(lift = 0) { translate([epaper_xy[0], epaper_xy[1], epaper_z + lift]) rotate([0, 0, epaper_rotation]) epaper_weact213(); }
module buttons(lift = 0) {
    for (b = buttons) translate([b[0], b[1], jb_height() + lift]) push_button(jb_height() - jb_ceiling_z(), button_lead_room, b[2]);
}
module buttons_2d() { for (b = buttons) translate([b[0], b[1]]) circle(d = button_bezel_d()); }
module light_pipes_2d() {  // the holes in the lid
    for (y = light_pipe_ys) translate([light_pipe_stem_x, y])
        square([light_pipe_stem_w, light_pipe_t] + 2 * [1, 1] * light_pipe_hole_clearance, center = true);
}
// One pipe's profile, in the box's X and Z: as it stands in the box.
function light_pipe_profile() = let(
    xa = light_pipe_led_x - light_pipe_w / 2, xb = light_pipe_led_x + light_pipe_w / 2,
    z0 = pcb_z + pcb_t + light_pipe_led_gap, zl = light_pipe_run_z[0], zh = light_pipe_run_z[1],
    s0 = light_pipe_stem_x - light_pipe_stem_w / 2, s1 = light_pipe_stem_x + light_pipe_stem_w / 2,
    zt = jb_height() + light_pipe_proud,
    n = round(light_pipe_stem_w / light_pipe_serration[0]),
    teeth = [for (i = [0:2 * n]) [s1 - i * light_pipe_stem_w / (2 * n), zt - (i % 2 == 1 ? light_pipe_serration[1] : 0)]])
    concat([[xa, z0], [xb, z0], [xb, zl], [xa, zh], [s1, zh]], teeth, [[s0, zh], [s0 + (zh - zl), zl], [xa, zl]]);
module light_pipe_2d() { polygon(light_pipe_profile()); }
module buttons_below_lid() {
    // up to just short of the lid's underside: the nuts touch it, as they should
    intersection() { buttons(0); translate([-100, -100, -10]) cube([200, 200, jb_ceiling_z() - 0.01 + 10]); }
}
module rdm() {
    translate([rdm_xy[0], rdm_xy[1], pcb_z + pcb_t]) rotate([0, 0, rdm_rotation]) rdm6300_on_sockets(rdm_socket_h, rdm_plug);
}
// In place: below the lid in the checks; whole, and lifted with the lid, when shown.
module light_pipes(lift = 0, below_lid = false) {
    // (the union: with lazy union on, a for's items would each be a child of the intersection)
    color("#e8f4ff", 0.8) translate([0, 0, lift]) intersection() {
        union() for (y = light_pipe_ys) translate([0, y, 0]) rotate([90, 0, 0])
            linear_extrude(light_pipe_t, center = true) light_pipe_2d();
        if (below_lid) translate([-100, -100, 0]) cube([200, 200, jb_ceiling_z() - 0.01]);
    }
}
module antenna() { translate([antenna_xy[0], antenna_xy[1], antenna_z]) rdm_antenna(); }
module lever() {  // on its side: its base towards -X, its levers towards +X, its poles stacked up Z
    translate([lever_xy[0], lever_xy[1], lever_z + lever_block()[0] / 2]) rotate([0, 90, 0]) lever_block(lever_angle);
}
// The space kept clear at a cable entry, along its axis, from 2 mm in from the wall (the inserts' tips).
module entry_keepout(kind, p) {
    n = abs(p[0]) > abs(p[1]) * 1.5 ? [-sign(p[0]), 0] : [0, -sign(p[1])];  // into the box
    translate([p[0], p[1], jb_entry_z()]) rotate([0, 0, atan2(n[1], n[0])]) rotate([0, 90, 0]) translate([0, 0, kind == "gland" ? 2 : jb_entry_proud() + 0.01]) {
        if (kind == "gland") { rotate([0, 0, 90]) cylinder(d = 24 / cos(30), h = 6, $fn = 6); cylinder(d = 9, h = 21); }
        else cylinder(d = 9, h = 15);
    }
}
module keepouts() { for (k = entry_keepouts) entry_keepout(k[0], k[1]); }
module part(i) {
    if (i == 0) esp32();
    if (i == 1) psu();
    if (i == 2) relay();
    if (i == 3) ct();
    if (i == 4) display();
    if (i == 5) buttons_below_lid();
    if (i == 6) rdm();
    if (i == 7) antenna();
    if (i == 8) lever();
    if (i == 9) keepouts();
    if (i == 10) light_pipes(below_lid = true);
}

module window_2d() {
    translate(window_xy) offset(window_r) square(window_size - 2 * [1, 1] * window_r, center = true);
}

jb_cut(cut_away) {
    junction_box_base();
    if (show_lid) translate([0, 0, lid_lift]) difference() {
        junction_box_lid();
        translate([0, 0, jb_ceiling_z() - 1]) linear_extrude(5) window_2d();
        for (b = buttons) translate([b[0], b[1], jb_ceiling_z() - 1]) linear_extrude(5) button_hole_2d();
        translate([0, 0, jb_ceiling_z() - 1]) linear_extrude(5) light_pipes_2d();
    }
}
if (show_lid) buttons(lid_lift);
light_pipes(show_lid ? lid_lift : 0);
// The lid's recesses, tinted so that they show from above, and the window's checks, drawn just above the lid.
// render(): computed properly even in preview, where OpenSCAD can't draw these intersections.
if (show_lid && show_lid_recesses) color("#7a9cc6", 0.45) translate([0, 0, lid_lift + jb_height() + 0.02])
    linear_extrude(0.05) jb_lid_recesses_2d();
if (show_lid) translate([0, 0, lid_lift + jb_height() + 0.1]) {
    color("orange") render() linear_extrude(0.1) intersection() { union() { window_2d(); buttons_2d(); light_pipes_2d(); } jb_lid_recesses_2d(); }
    color("red") render() linear_extrude(0.1) difference() { union() { window_2d(); buttons_2d(); light_pipes_2d(); } jb_lid_flat_2d(); }
    color("red") render() linear_extrude(0.1) intersection() { window_2d(); light_pipes_2d(); }
    color("red") render() linear_extrude(0.1) intersection() { window_2d(); buttons_2d(); }
}
if (show_cavity) %jb_cavity();
if (show_keepouts) color("orange", 0.35) keepouts();
contents(show_lid ? lid_lift : 0);

// What runs into the box, and modules that run into each other (with the box closed, and the parts nobody has
// modelled taken as solid envelopes).
module collisions() {
    intersection() {  // the buttons pass through the lid on purpose: only what's under it is checked
        buttons_below_lid($solid_envelopes = true);
        difference() {
            translate([0, 0, -1]) linear_extrude(jb_height() + 2) offset(10) square(jb_outer(), center = true);
            jb_cavity(0, floor_screws = false, open = [for (k = entry_keepouts) if (k[0] == "gland") k[1]]);
        }
    }
    intersection() {
        union() { contents(0, $solid_envelopes = true); keepouts(); light_pipes(below_lid = true); }
        difference() {
            translate([0, 0, -1]) linear_extrude(jb_height() + 2) offset(10) square(jb_outer(), center = true);
            jb_cavity(0, floor_screws = false, open = [for (k = entry_keepouts) if (k[0] == "gland") k[1]]);
        }
    }
}
module overlaps() {
    for (i = [0:10], j = [0:10]) if (i < j) intersection() { part(i, $solid_envelopes = true); part(j, $solid_envelopes = true); }
}
// render(): computed properly, even in preview, where OpenSCAD can't draw an intersection with a difference in it.
// Where things collide is usually hidden inside them, so each check is also drawn as a flat marker of its outline
// just above the closed lid: visible from above, or from the side with the lid off.
if (show_collisions) {
    color("red") render() collisions();
    color("red") translate([0, 0, jb_height() + 0.5]) linear_extrude(0.3) projection() render() collisions();
}
if (show_overlaps) {
    color("magenta") render() overlaps();
    color("magenta") translate([0, 0, jb_height() + 0.9]) linear_extrude(0.3) projection() render() overlaps();
}

// Reports
let(room = jb_clear_at(pcb_z))
    if (pcb_size[0] > room[0] || pcb_size[1] > room[1])
        echo(str("NOTE: the PCB (", pcb_size, ") is wider than the gap between the ribs at its height (", room,
            "): it needs notches for them"));
echo(str("At the PCB's height: between the walls ", jb_wall_at(pcb_z), ", between the ribs ", jb_clear_at(pcb_z)));
echo(str("ESP32 top at z = ", pcb_z + pcb_t + socket_h + esp32_height(), "; power supply top at z = ",
    pcb_z + pcb_t + psu_spacer() + psu_pcb_t() + psu_height(), "; lid underside at z = ", jb_ceiling_z()));
// The window against the display's active area (both centred where they are put, so this is all it takes).
active = epaper_rotation % 180 == 0 ? epaper_active() : [epaper_active()[1], epaper_active()[0]];
win_lo = window_xy - window_size / 2; win_hi = window_xy + window_size / 2;
act_lo = epaper_xy - active / 2; act_hi = epaper_xy + active / 2;
echo(str("Window ", window_size, " at ", window_xy, "; active area ", active, " at ", epaper_xy, ": ",
    (win_lo[0] <= act_lo[0] && win_lo[1] <= act_lo[1] && win_hi[0] >= act_hi[0] && win_hi[1] >= act_hi[1])
        ? "the whole active area shows" : "WARNING: the window hides part of the active area"));
