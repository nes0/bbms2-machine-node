// The skeleton: an FDM-printed frame that floats in the box and holds everything but the buttons, which are the
// only things fixed in the lid. The third draft, in three printed parts:
//
//  - The lower frame: stands on the floor; takes the PCB, the piezo disc and the lever block. Nothing of it is
//    over the PCB, so the PCB drops in from above.
//  - The deck: the display and the RFID antenna, and the light pipes' ladder. It sits on the lower frame's
//    uprights, on pegs that are a friction fit in holes in it.
//  - The flap: hinged to the deck along the display's right-hand end, on a 1.75 mm filament pin. Closed, it cups
//    the lever block's top, as a recess in the lower frame cups its bottom.
//
// Putting it together:
//  1. Glue the piezo disc into its recess (it faces the entry, and can't be reached once the frame is in).
//  2. Drop the PCB in: its front edge under the lip along the front, then its back edge down past the back's
//     snap clips. Rounded nubs go up through it into the power supply's mounting holes. Plug the ESP32 into its
//     sockets, and the antenna's lead onto the RFID reader from below.
//  3. Lower the frame into the box. Nothing on it lies over (or under) the cable entries' bosses or the walls'
//     bumps, so it goes straight down past them.
//  4. Press the lever block, wired outside the box, into its recess; press the deck onto the pegs, the display
//     onto its nubs and the antenna over its wall; close the flap over the block. The lid, 0.4 above the flap,
//     keeps it closed.
//
// Every piece is cut to `jb_cavity(clearance, drop = true)`: clear of the walls, ribs, bosses, bumps, knock-outs
// and screw heads, and of the space under each boss and bump.
//
// part = "assembly" (shown with the box and the parts; anything the skeleton runs into in magenta), "lower",
// "deck", "flap" (each the way up it prints), "check" (just the collisions), "swing" (what the flap, opened
// `flap_open` degrees, runs into) or "drop" (what of the lower frame is over the PCB's parts: nothing should be).

use <junction_box.scad>
use <modules.scad>
use <layout.scad>
include <pcb_holes.scad>

part = "assembly";
check = -1;             // with part = "check": -1 everything; 0-10 one of layout.scad's parts; 11 the piezo; 12 the lead tails
check_part = "all";     // with part = "check": "all", or one of "lower", "deck", "flap"
clearance = 0.3;        // to the box everywhere (fit_test.scad's result goes here)
peg_fit = 0.15;         // a peg's hole, wider than the peg: a friction fit (tune to the printer)
block_fit = 0.0;        // the lever block's recess and cup, wider than the block each side: 0 grips (tune to the printer)
show_box = true;
show_parts = true;
flap_open = 0;          // degrees, to see the flap swing

floor_z = jb_floor_z();
ceil_z = jb_ceiling_z();
pcb = L_pcb(); pcb_bot = pcb[2]; pcb_top = pcb[2] + pcb[3];
pcb_x = [pcb[0][0] - pcb[1][0] / 2, pcb[0][0] + pcb[1][0] / 2];   // -56, 28
pcb_y = [pcb[0][1] - pcb[1][1] / 2, pcb[0][1] + pcb[1][1] / 2];   // -29, 31
ep = L_epaper(); ep_xy = ep[0]; ep_bot = ep[2]; ep_rest = ep_bot - 0.05;   // the display rests on the tray, 0.05 above it in the model
ep_size = epaper_pcb();
ep_x = [ep_xy[0] - ep_size[0] / 2, ep_xy[0] + ep_size[0] / 2];    // -59, 13
ep_y = [ep_xy[1] - ep_size[1] / 2, ep_xy[1] + ep_size[1] / 2];    // -36, -6
ant = L_antenna(); ant_xy = ant[0]; ant_bot = ant[1];
ant_x = [ant_xy[0] - rdm_antenna()[0] / 2, ant_xy[0] + rdm_antenna()[0] / 2];
ant_y = [ant_xy[1] - rdm_antenna()[1] / 2, ant_xy[1] + rdm_antenna()[1] / 2];
ant_iy = [ant_xy[1] - rdm_antenna_inner()[1] / 2, ant_xy[1] + rdm_antenna_inner()[1] / 2];
lev = L_lever(); lev_xy = lev[0]; lev_z = lev[1];
psu = L_psu(); psu_top = psu[2] + psu_pcb_t() + psu_height();   // 31.0, on its headers' plastic

pipes = L_pipes();
wall = jb_wall_floor() / 2;    // [60, 37.5]: the inside of the walls at the floor

rail_w = 8;            // the ring round the walls, at the floor
rail_h = 3.5;
boss = 3;              // round each rib, beyond its clearance
boss_h = 5.5;
bar_w = 5;             // the bars under the PCB, at the floor
bar_h = 3.5;
tail = 2.5;            // below the PCB: its through-hole parts' lead tails and solder reach down this far
screw_cap = 1.5;       // over the floor screws' heads' recesses (they're cut from the ring, which is barely higher)
lead_x = ant_xy[0];    // the antenna's leads, from half way along the coil's back side: down between the bosses
lead_ch = [3, 1.5];    //   there (x -38.8 to -30.5), and their channel under the frame: width, height

split_z = ant_bot - 0.05 - 1.7;   // 31.7: the deck's underside, flat all over (it prints on it), and the uprights'
                                  // tops; 0.7 over the power supply on its headers
top_z = ceil_z - 0.4;             // the tops of the deck's beams and the flap, under the lid
ct_clear = 0.5;                   // the deck's cut-out over the CT (too tall to go under it): this much clear of it
front_strip = [-wall[1] + jb_entry_proud() + 0.5, pcb_y[0] - 0.3];   // between the front's bosses and the PCB: y -33.5 to -29.3

// Pegs, up from the lower frame's uprights into holes in the deck: [x, y, length]. Those under the display are
// as long as the deck is thick there (through it, up to just under the display).
peg_d = 2.4;
peg_short = ep_rest - split_z - 0.1;   // 1.45
pegs = [[-53.5, -31.3, peg_short], [-46.5, -31.6, peg_short], [-3, -31.6, peg_short], [7.5, -31.3, peg_short],
        [-58, 34.3, 4], [-14.5, 34.5, 4]];

// The lever block: [x from, x to] (base to levers), [y from, y to], [z from, z to]
lev_len = lever_block()[1]; lev_h = lever_block()[0]; lev_w = lever_block()[2];   // 40 along Y, 29.2 high, 14.8 across
lb_x = [lev_xy[0], lev_xy[0] + lev_w];
lb_y = [lev_xy[1] - lev_len / 2, lev_xy[1] + lev_len / 2];
lb_z = [lev_z, lev_z + lev_h];
cup = 3.3;                       // how far the recess and the flap's cup come up (and down) its sides: short of the levers
cup_wall = 2.2;
wire_gap = lb_x[0] + 7;          // at its ends, no wall from its base side to here: the wires come out there
// The flap's hinge: its axis along Y, beside the display's right-hand end and on over the power supply; nine
// knuckles along it, the deck's (five, both ends) and the flap's in turn, 0.2 apart; the pin, 1.75 mm filament.
// They stop short of the CT, which is too tall to have a knuckle over it.
hinge = [ep_x[1] + 4.3, top_z - 1.8];      // x, z of the axis: 17.3, 33.8
knuckle_r = 1.8;
pin_d = 1.85;
knuckle_n = 9; knuckle_l = 3.4;
knuckles = [for (i = [0 : knuckle_n - 1]) let(y0 = -16.6 + i * (knuckle_l + 0.2))
    [y0, y0 + knuckle_l, i % 2 == 0 ? "deck" : "flap"]];                  // y -16.6 to 15.6
ct_top = pcb_top + ct_body()[2];          // 32.7
// The deck's plate right of the antenna is cut off behind this line: from 2 behind the last knuckle, at the
// plate's right-hand edge, to the back wall 5 right of the antenna.
plate_cut = [[ep_x[1] + 2.3, knuckles[knuckle_n - 1][1] + 2], [ant_x[1] + 5, wall[1] + 2]];   // (15.3, 17.6), (-5.9, 39.5)

gland_gap = [10, 39];           // the floor's ring is cut away in front of the gland: its nut comes down to 0.75 above the floor
piezo = [-24.5, 27];            // its centre along the front wall (the entry's), and its diameter
piezo_z = floor_z + 0.3 + piezo[1] / 2;    // 17.3: its bottom 0.3 above the floor, its top under the deck
piezo_t = 0.55;                 // a 27 mm brass disc and its ceramic
piezo_face = -wall[1] + jb_entry_proud() + 0.35;  // its front 0.35 off the entry's boss
piezo_back = piezo_face + piezo_t;                // the bottom of its recess

// The light pipes' runs, across the antenna's middle: [y from, y to] of each, with 0.2 clear; and [x from, x to]
// of them all, with 0.3 clear: the stem's left side to the leg's right.
pipe_y = [for (y = pipes[0]) [y - pipes[3] / 2 - 0.2, y + pipes[3] / 2 + 0.2]];
pipe_x = [pipes[5] - pipes[6] / 2 - 0.3, pipes[1] + pipes[2] / 2 + 0.3];

// ------------------------------------------------------------------------------------------------------------------
module box_ring(w, h, z) {      // a band round the inside of the walls, w wide, h high, from z
    translate([0, 0, z]) linear_extrude(h) difference() {
        offset(5) square(2 * wall + [10, 10], center = true);
        offset(r = jb_wall_floor_r()) square(2 * wall - 2 * [1, 1] * (jb_wall_floor_r() + w), center = true);
    }
}
module bar(a, b, w = bar_w, h = bar_h, z = floor_z) {   // a straight bar on the floor, from a to b
    hull() for (p = [a, b]) translate([p[0], p[1], z]) cylinder(d = w, h = h, $fn = 24);
}
module block(x, y, z) { translate([x[0], y[0], z[0]]) cube([x[1] - x[0], y[1] - y[0], z[1] - z[0]]); }

// A rounded nub, d across, h high, its tip a hemisphere.
module nub(d, h) {
    hull() { cylinder(d = d, h = h - d / 2, $fn = 24); translate([0, 0, h - d / 2]) sphere(d = d, $fn = 24); }
}

// === The lower frame ==============================================================================================

// The ring round the walls, and a boss round each rib, standing in from it.
module rails() {
    d = jb_rib_depth() + clearance + boss; t = jb_rib_t() / 2 + clearance + boss;
    difference() {
        union() {
            box_ring(rail_w, rail_h, floor_z);
            for (s = [-1, 1], y = jb_end_rib_y())
                block(s < 0 ? [-wall[0] - 2, -wall[0] + d] : [wall[0] - d, wall[0] + 2], [y - t, y + t], [floor_z, floor_z + boss_h]);
            for (s = [-1, 1], x = jb_side_rib_x())
                block([x - t, x + t], s < 0 ? [-wall[1] - 2, -wall[1] + d] : [wall[1] - d, wall[1] + 2], [floor_z, floor_z + boss_h]);
        }
        block(gland_gap, [-50, -20], [0, 20]);
    }
}

// The uprights. At the corners: the back-right one up to the lid; the front-right one up under the Stop button's
// body, braced along both walls and tied to the lever block's recess by a plate on the floor (under the cables'
// kept-clear spaces); the back-left and front-left ones up to the deck, with ledges under the PCB's corners.
// Along the front, outside the PCB, a wall up to the deck (the piezo's in it), and a post at its right-hand end;
// at the back, a wall right of the ESP32's end. The deck's pegs stand on these.
module uprights() {
    block([-wall[0] - 2, -56.3], [30, wall[1] + 2], [floor_z, split_z]);                     // back-left
    block([-56.3, -54.2], [29.8, pcb_y[1] + 0.2], [floor_z, pcb_bot]);                      //   its ledge
    block([-wall[0] - 2, -51.5], [-wall[1] - 2, front_strip[1]], [floor_z, split_z]);       // front-left
    block([53, wall[0] + 2], [30.5, wall[1] + 2], [floor_z, ceil_z - 0.1]);                 // back-right
    block([53, wall[0] + 2], [-wall[1] - 2, -30.5], [floor_z, 27]);                         // front-right
    block([39, wall[0] + 2], [-wall[1] - 2, -30.5], [floor_z, 10]);                         //   its braces
    block([53, wall[0] + 2], [-30.5, lb_y[0]], [floor_z, 10]);
    block([41, wall[0] + 2], [-wall[1] - 2, lb_y[0]], [floor_z, floor_z + 3]);              //   and its plate
    block([-53, 10.3], front_strip, [floor_z, split_z]);                                    // the front wall
    block([6.6, 10.3], [-wall[1] - 2, front_strip[1]], [floor_z, split_z]);                 //   its right-hand post
    block([-27.2, ant_x[1]], [31.4, 33.4], [floor_z, split_z]);                              // the back wall
    block([-18.2, ant_x[1]], [31.4, wall[1] + 2], [floor_z, split_z]);
    block([-wall[0] - 2, -52.5], [-11.5, -8.5], [floor_z, pcb_bot]);                         // a post under the PCB's left edge
}

module pegs() {
    for (p = pegs) translate([p[0], p[1], split_z - 0.01]) hull() {
        cylinder(d = peg_d, h = p[2] - 0.3 + 0.01, $fn = 24);
        cylinder(d = peg_d - 0.6, h = p[2] + 0.01, $fn = 24);     // a lead-in
    }
}

// Under the power supply's four mounting holes: a post up to the PCB, a rounded nub up through it and the gap
// under the supply (its headers' plastic) into the supply's hole.
module psu_posts() {
    for (h = pcb_npth()) translate([h[0], h[1], floor_z]) {
        cylinder(d = 7, h = pcb_bot - floor_z, $fn = 32);
        translate([0, 0, pcb_bot - floor_z - 0.01]) nub(h[2] - 0.3, psu[2] - pcb_bot + 1.4);
    }
}

// Bars on the floor, under the PCB (below its lead tails), joining the posts to the ring and the block's recess.
module floor_bars() {
    n = pcb_npth();
    xr = lb_x[0] - 3;
    bar([-wall[0] + 1, -12], [xr, -12]);
    bar([-wall[0] + 1, 10.8], [xr, 10.8]);
    for (h = n) if (h[1] < 0) bar([h[0], -12], [h[0], h[1]]);
    bar([2, 10.8], [2, wall[1] - 1]);
    bar([-12, -wall[1] + 1], [-12, -12]);
}

// Along the PCB's front edge, the front wall's foot: a ledge under the board and a lip over it, 0.15 clear. The
// board's front edge goes in under the lip first.
module front_lip() {
    e = pcb_y[0] - 0.15;
    block([-wall[0] - 1, 9.5], [e - 2.3, e], [floor_z, pcb_top + 1.0]);
    block([-wall[0] - 1, 9.5], [e - 0.01, e + 1.0], [pcb_bot - 2, pcb_bot]);
    block([-wall[0] - 1, 9.5], [e - 0.01, e + 0.55], [pcb_top + 0.15, pcb_top + 1.0]);
}

// A snap clip on the PCB's back edge at x: a tab, free to flex outwards, with a ledge under the board and a bead
// over its top edge (rounded, so the board pushes it aside on the way down), and a foot out to the ring.
module back_clip(x, len = 6) {
    e = pcb_y[1];
    translate([x, e, 0]) {
        block([-len / 2, len / 2], [0.1, 1.7], [floor_z, pcb_top + 0.9]);
        block([-len / 2, len / 2], [-1.0, 0.11], [floor_z, pcb_bot]);
        translate([-len / 2, 0.1, pcb_top + 0.45]) rotate([0, 90, 0]) cylinder(r = 0.45, h = len, $fn = 16);
        block([-len / 2, len / 2], [0.1, 8], [floor_z, floor_z + rail_h]);
    }
}
module back_clips() { for (x = [-42, -5, 23]) back_clip(x); }

// The lever block's recess, cupping its bottom: a floor, out to the right-hand wall; and walls round it, up its
// sides as far as `cup` (short of its levers), but for its ends' base side, where the wires come out.
module lever_recess() {
    f = block_fit;
    y = [lb_y[0] - f - cup_wall, lb_y[1] + f + cup_wall];
    z = [floor_z, lb_z[0] + cup];
    block([lb_x[0] - 6, wall[0] + 2], y, [floor_z, lb_z[0]]);
    block([lb_x[0] - 6, lb_x[0] - f], y, z);                                    // its base side (under the PCB)
    block([lb_x[1] + f, lb_x[1] + f + cup_wall], y, z);                         // its levers' side
    for (e = [[y[0], lb_y[0] - f], [lb_y[1] + f, y[1]]]) block([wire_gap, lb_x[1] + f + cup_wall], e, z);
}

// The piezo's plate: the front wall, from the wall to the PCB's edge, either side of the disc; and cut into it, the
// disc's recess, open towards the entry, its rim a ledge 1.2 wide to glue the disc's edge to. Behind the disc,
// room for it to flex and for its wires' solder joints (1.4 deep), and above the PCB's edge a way through for
// the wires.
module piezo_holder() {
    c = piezo[0]; R = piezo[1] / 2;
    block([c - R - 2.6, c + R + 2.6], [-wall[1] - 2, front_strip[1]], [floor_z, split_z]);
}
module piezo_recess() {
    c = piezo[0]; R = piezo[1] / 2;
    module disc(r, y0, y1) translate([c, y0, piezo_z]) rotate([-90, 0, 0]) cylinder(r = r, h = y1 - y0, $fn = 96);
    disc(R + 0.3, -50, piezo_back + 0.05);     // (0.05 for the glue)
    disc(R - 1.2, piezo_back - 0.1, piezo_back + 1.4);
    intersection() {
        disc(R - 1.2, piezo_back - 0.1, front_strip[1] + 0.1);
        block([-100, 100], [-100, 100], [pcb_top + 1.5, 100]);
    }
}

module lower_raw() {
    difference() {
        union() {
            rails(); uprights(); psu_posts(); floor_bars(); front_lip(); back_clips(); lever_recess(); piezo_holder();
            screw_caps();
        }
        piezo_recess();
        lead_channel();
    }
}

// Over the floor's two screw holes: a cap round the room for the screw's head (cut from it by jb_cavity), 2 beyond
// it all round and screw_cap over it; with holes for any leads above it that reach down into it (the RFID reader's
// header pins: their long ends, 4.4 below the PCB).
module screw_caps() {
    difference() {
        union() for (p = jb_floor_screws()) translate([p[0], p[1], floor_z])
            cylinder(d = jb_screw_head()[0] + 2 * clearance + 4, h = jb_screw_head()[1] + clearance + screw_cap, $fn = 48);
        for (p = pcb_tht()) translate([p[1], p[2], 7]) cylinder(d = p[3] + 0.6, h = pcb_bot, $fn = 16);   // (the pins end at 7.5)
    }
}

// The antenna's leads come out of the coil's back side, on its outside, and drop down outside the frame between
// the back wall's two left-hand entries' bosses. At the floor: a slot through the ring at the wall, its full
// height, and from it a tunnel under the ring and the floor bar, on towards the RFID reader's plug.
module lead_channel() {
    w = lead_ch[0] / 2;
    block([lead_x - w, lead_x + w], [wall[1] - 2.5, wall[1] + 3], [floor_z - 1, floor_z + rail_h + 1]);
    block([lead_x - w, lead_x + w], [5, wall[1]], [floor_z - 1, floor_z + lead_ch[1]]);
}

// === The deck =====================================================================================================

// The display's tray (a frame under its edges, with nubs in its holes that it's a friction fit on), the antenna's
// mount, the plate between them, and pads over the lower frame's uprights, with the pegs' holes.
module deck_raw() {
    difference() {
        union() {
            translate([ep_xy[0], ep_xy[1], split_z]) linear_extrude(ep_rest - split_z) difference() {
                square(ep_size, center = true);
                square(ep_size - [7, 7], center = true);
            }
            block([-wall[0] - 1, ant_x[1]], [ep_y[1] - 3.5, ant_iy[0] + 0.5], [split_z, ep_rest]);
            antenna_mount();
            deck_beams();
            hinge_deck();
            for (p = pegs) let(tall = p[2] > 3) translate([p[0], p[1], 0]) difference() {      // the pads
                block([-2.5, 2.5], [-2.5, 2.5], [split_z, tall ? top_z : ep_rest]);
                if (tall) translate([ant_xy[0] - p[0], ant_xy[1] - p[1], ant_bot - 0.3]) linear_extrude(10) offset(0.3) rdm_antenna_outer_2d();
            }
        }
        for (p = pegs) translate([p[0], p[1], split_z - 1]) cylinder(d = peg_d + peg_fit, h = 1 + p[2] + 0.5, $fn = 24);
        pipe_slots();
        // over the CT, cut away (open to the right, where the deck ends), so that the underside stays flat
        translate([0, 0, split_z - 1]) linear_extrude(10) offset(delta = ct_clear)
            hull() for (d = [0, 10]) translate([d, 0]) projection() layout_part(3);
    }
    // the display's nubs: through its holes (no clearance, for it to grip), rounded over, up to 0.2 under the lid
    for (h = epaper_holes()) translate([ep_xy[0] + h[0], ep_xy[1] + h[1], ep_rest - 0.01])
        nub(epaper_hole_d(), ceil_z - 0.2 - ep_rest);
}

// The antenna's ring, under its coil and inside it; on it, inside the coil, a wall that the coil drops over (0.25
// clear), with a lead-in at its top and a gap for the coil's leads half way along its front side (the back side's
// gap, for the light pipes, is filled in again by their block, but for their slots). Across the middle, the bridge,
// and the pipes' block.
module antenna_mount() {
    t = 1.6; c = 0.25;
    ring_top = ant_bot - 0.05; wall_top = ant_bot + rdm_antenna()[2] - 0.35;
    lead_gap = [ant_xy[0] - 5, ant_xy[0] + 5];
    back_gap = [min(lead_gap[0], pipe_x[0]), max(lead_gap[1], pipe_x[1])];
    // (the back light pipe's run comes within 1.4 of the coil: its slot, cut from the whole deck, cuts the ring)
    translate([ant_xy[0], ant_xy[1], split_z]) linear_extrude(ring_top - split_z) difference() {
        rdm_antenna_outer_2d(); offset(-c - t) rdm_antenna_inner_2d();
    }
    difference() {
        translate([ant_xy[0], ant_xy[1], ring_top - 0.01]) difference() {
            linear_extrude(wall_top - ring_top + 0.01) offset(-c) rdm_antenna_inner_2d();
            translate([0, 0, -1]) linear_extrude(10) offset(-c - t) rdm_antenna_inner_2d();
            // the lead-in: the wall's outer edge chamfered 0.6
            translate([0, 0, wall_top - ring_top + 0.01]) difference() {
                translate([0, 0, -0.6]) linear_extrude(1) offset(2) rdm_antenna_inner_2d();
                hull() {
                    translate([0, 0, -0.6]) linear_extrude(0.01) offset(-c) rdm_antenna_inner_2d();
                    linear_extrude(0.01) offset(-c - 0.6) rdm_antenna_inner_2d();
                }
                translate([0, 0, -1]) linear_extrude(3) offset(-c - 0.6) rdm_antenna_inner_2d();
            }
        }
        block(lead_gap, [-50, ant_xy[1]], [ring_top - 0.1, 40]);
        block(back_gap, [ant_xy[1], 50], [ring_top - 0.1, 40]);
    }
    // the bridge: from the ring's front side to the ladder's first rung, right of the pipes and the leads
    bx = [pipe_x[1] + 0.3, pipe_x[1] + 4.3];
    block(bx, [ant_iy[0] + 0.2, pipe_y[0][0] - 2], [split_z, top_z]);
    // the pipes' block: solid round their runs, from 2 in front of the front one to the wall's back face (its last
    // 0.6 lower, the wall's lead-in), 2 beyond the wall's back gap either side; pipe_slots(), cut from the whole
    // deck, are the pipes' slots in it
    bxx = [back_gap[0] - 2, max(back_gap[1] + 2, bx[1])];
    difference() {
        union() {
            block(bxx, [pipe_y[0][0] - 2, ant_iy[1] - c - 0.6], [split_z, top_z]);
            block(bxx, [pipe_y[0][0] - 2, ant_iy[1] - c], [split_z, wall_top - 0.6]);
        }
        // clear of the coil, where the rails reach its inside
        translate([ant_xy[0], ant_xy[1], ring_top]) linear_extrude(10) difference() { offset(1) rdm_antenna_outer_2d(); offset(-c) rdm_antenna_inner_2d(); }
    }
}

// The beam between the display and the antenna; the beam up the display's right-hand end, and the block in front of
// it; and the plate right of the antenna, from that beam to the back wall and the hinge, over the power supply (and
// the CT: cut away over it in deck_raw), tied into the antenna's ring and, behind the antenna, to the back
// wall's peg. Its back right corner is cut off on a diagonal, from just behind the hinge's last knuckle to the
// back wall right of the antenna, over part of the CT: what's left is a band from the hinge to the peg.
module deck_beams() {
    block([-wall[0] - 1, ep_x[1] + 2.3], [ep_y[1] + 0.3, ant_y[0] - 0.3], [split_z, top_z]);
    // the back-left corner: a rail up the coil's left side, from the beam to the back wall, and the corner round the
    // coil's, solid under it (down from 0.3 under the coil), joining the back-left peg's pad to them and the ring
    difference() {
        union() {
            block([-wall[0] - 1, ant_x[0] - 0.3], [ep_y[1] + 0.3, wall[1] + 2], [split_z, top_z]);
            block([-wall[0] - 1, ant_x[0] + 6], [ant_y[1] - 6, wall[1] + 2], [split_z, top_z]);
        }
        translate([ant_xy[0], ant_xy[1], ant_bot - 0.3]) linear_extrude(10) offset(0.3) rdm_antenna_outer_2d();
    }
    difference() {     // clear of the coil, 0.3 round it
        union() {
            block([ant_x[1] + 0.3, ep_x[1] + 2.3], [ep_y[1] + 0.3, wall[1] + 2], [split_z, top_z]);
            block([ant_x[1] - 2, ant_x[1] + 0.31], [ant_y[0] + rdm_antenna_outer_r(), ant_y[1] - rdm_antenna_outer_r()], [split_z, ant_bot - 0.05]);
            block([-18.2, ant_x[1] + 0.31], [ant_y[1] - rdm_antenna_outer_r(), wall[1] + 2], [split_z, top_z]);
        }
        translate([ant_xy[0], ant_xy[1], ant_bot - 0.3]) linear_extrude(10) offset(0.3) rdm_antenna_outer_2d();
        translate([0, 0, split_z - 1]) linear_extrude(10) polygon([plate_cut[0], plate_cut[1],
            plate_cut[1] + [0, 10], [plate_cut[0][0] + 30, plate_cut[1][1] + 10], plate_cut[0] + [30, 0]]);
    }
    block([ant_x[1], ep_x[1] + 2.3], [ep_y[1] - 1, ep_y[1] + 0.31], [split_z, ep_rest]);   // under the display's edges
    block([ep_x[1] - 1, ep_x[1] + 0.31], [ep_y[0], ep_y[1]], [split_z, ep_rest]);
    block([ep_x[1] + 0.3, ep_x[1] + 2.3], [ep_y[0], ep_y[1] + 0.3], [split_z, top_z]);
    block([6, ep_x[1] + 2.3], [ep_y[0], front_strip[1]], [split_z, ep_rest]);
}

// Each light pipe's slot: its profile swept straight up (it drops in from above), 0.2 wider at its ends, and 0.2
// clear either side of its sheet. Its run (and the chamfer under its stem) rests on the slot's floor; its leg goes
// on down, through the deck, to its LED. So it stands in place without the lid.
module pipe_slots() {
    for (y = pipes[0]) translate([0, y, 0]) rotate([90, 0, 0]) linear_extrude(pipes[3] + 0.4, center = true)
        minkowski() { light_pipe_2d(); translate([-0.2, 0]) square([0.4, 30]); }
}

module knuckle(k) {
    translate([hinge[0], k[1], hinge[1]]) rotate([90, 0, 0]) cylinder(r = knuckle_r, h = k[1] - k[0], $fn = 32);
}
module pin_hole() {
    translate([hinge[0], 0, hinge[1]]) rotate([90, 0, 0]) cylinder(d = pin_d, h = 100, center = true, $fn = 16);
}
// The deck's knuckles, on webs from the beam up the display's end, down to the deck's underside (it prints flat).
module hinge_deck() {
    difference() {     // (the union: with lazy union on, the for's items would each be a child of the difference)
        union() for (k = knuckles) if (k[2] == "deck") hull() {
            knuckle(k);
            block([ep_x[1] + 2.2, hinge[0]], [k[0], k[1]], [split_z, top_z]);
        }
        pin_hole();
    }
}

// === The flap =====================================================================================================

// A plate under the lid, from the hinge over the lever block's top, and a cup on it round the block's top: walls
// down its sides as far as `cup`, but for its base side (which would hit the block's top edge as the flap swings
// shut) and its ends' base side (the wires). Its middle knuckle, between the deck's.
module flap_raw() {
    f = block_fit;
    y = [lb_y[0] - f - cup_wall, lb_y[1] + f + cup_wall];
    z = [lb_z[1] - cup, lb_z[1] + f];
    x_end = lb_x[1] + f + 0.75;        // under the Fault button's nut and washer, just: 0.25 off the nut, 0.05 off the washer
    difference() {
        union() {
            // the arm, along the whole hinge; thicker, down to the knuckles' bottoms, short of the block's top
            // edge (1 clear of the power supply; it swings up, away from it)
            block([hinge[0] + knuckle_r + 0.2, x_end], [knuckles[0][0], knuckles[knuckle_n - 1][1]], [lb_z[1] + f, top_z]);
            block([hinge[0] + knuckle_r + 0.2, lb_x[0] - 1.5], [knuckles[0][0], knuckles[knuckle_n - 1][1]], [hinge[1] - knuckle_r, top_z]);
            block([lb_x[0] - 3, x_end], y, [lb_z[1] + f, top_z]);                                                // over the block
            block([lb_x[1] + f, x_end], y, z);                                                                    // its levers' side
            for (e = [[y[0], lb_y[0] - f], [lb_y[1] + f, y[1]]]) block([wire_gap, x_end], e, z);
            for (k = knuckles) if (k[2] == "flap") hull() {
                knuckle(k);
                block([hinge[0], hinge[0] + knuckle_r + 0.21], [k[0], k[1]], [hinge[1], top_z]);
            }
        }
        pin_hole();
    }
}

// ==================================================================================================================

module lower() { color("#e07b39") render() intersection() { lower_raw(); jb_cavity(clearance, drop = true); } pegs(); }
module deck() { color("#d6a13a") render() intersection() { deck_raw(); jb_cavity(clearance, drop = true); } }
module flap(a = 0) {
    color("#c7643a") translate([hinge[0], 0, hinge[1]]) rotate([0, -a, 0]) translate([-hinge[0], 0, -hinge[1]])
        render() intersection() { flap_raw(); jb_cavity(clearance); }
}
module skeleton() { lower(); deck(); flap(flap_open); }

module piezo_disc() {
    color("#c9a227") translate([piezo[0], piezo_face, piezo_z]) rotate([-90, 0, 0]) cylinder(d = piezo[1], h = piezo_t, $fn = 96);
}
module tails() {
    for (p = pcb_tht()) translate([p[1], p[2], pcb_bot - tail]) cylinder(d = p[3] + 0.4, h = tail, $fn = 16);
}
// What it mustn't run into, but for the PCB itself (the lip and clips grip it): the parts, the cable entries'
// kept-clear spaces, the buttons and light pipes, the piezo, and the lead tails under the PCB.
module obstacles() {
    for (i = [0:10]) layout_part(i);
    piezo_disc();
    tails();
}
// Over the parts the PCB carries in as it's lowered in (not the ESP32: it plugs in after), and the lead tails.
module lowered_through() {
    for (i = [1, 2, 3, 6]) hull() { layout_part(i); translate([0, 0, 40]) layout_part(i); }
    for (p = pcb_tht()) translate([p[1], p[2], pcb_bot - tail]) cylinder(d = p[3] + 0.4, h = 40, $fn = 16);
}

if (part == "lower") {
    lower();
} else if (part == "deck") {
    translate([0, 0, -split_z]) deck();
} else if (part == "flap") {
    rotate([180, 0, 0]) translate([0, 0, -top_z]) flap();
} else if (part == "check") {
    color("magenta") render() intersection() {
        if (check_part == "lower") lower(); else if (check_part == "deck") deck(); else if (check_part == "flap") flap(); else skeleton();
        if (check < 0) obstacles(); else if (check <= 10) layout_part(check); else if (check == 11) piezo_disc(); else tails();
    }
    // and the three parts, with each other (the pegs in their holes, the knuckles side by side)
    if (check_part == "all") {
        color("red") render() intersection() { lower(); deck(); }
        color("red") render() intersection() { deck(); flap(); }
        color("red") render() intersection() { lower(); flap(); }
    }
} else if (part == "swing") {
    // the flap, opened flap_open degrees, against the deck, the lower frame and the parts: nothing in its way
    color("magenta") render() intersection() { flap(flap_open); union() { deck(); lower(); obstacles(); } }
} else if (part == "drop") {
    // (not the power supply's posts: their nubs go up into its holes, which its model hasn't got)
    color("magenta") render() intersection() {
        difference() { lower(); psu_posts(); }
        lowered_through();
        translate([-100, -100, pcb_bot - tail - 0.3]) cube([200, 200, 50]);
    }
} else {
    skeleton();
    if (show_parts) { layout_contents(); piezo_disc(); }
    if (show_box) %junction_box_base();
    color("magenta") render() intersection() { skeleton(); obstacles(); }
}
