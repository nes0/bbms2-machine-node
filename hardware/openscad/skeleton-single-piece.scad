// The skeleton: an FDM-printed frame that floats in the box and holds everything but the buttons, which are the
// only things fixed in the lid. The second draft, after a trial print of the first.
//
// How it goes together:
//  1. The PCB, populated, slides in from the left-hand end, in the plane of the board, along a groove under each
//     of its long edges, until its right-hand edge goes into a slot in the lever block's tab. Every part of the
//     skeleton keeps clear of what sweeps through as it slides in: the modules on the board, and the lead tails
//     under it. The antenna's lead is plugged onto P2 from below after.
//  2. The skeleton, with the PCB in it, is lowered into the box: nothing on it lies over (or under) the cable
//     entries' bosses or the walls' bumps, so it goes straight down past them. In the box, the end wall's bosses
//     stop the PCB sliding back out (they're 0.5 from its edge).
//  3. The lever block, wired outside the box, goes into its pocket: its top tipped in under the rail along the
//     tab's top, then its bottom swung down into the pocket. Then the display goes onto its nubs and the antenna
//     over its wall (these two overhang the entries' bosses, so they go in once the skeleton's in the box).
//     The piezo disc is glued into its recess before the skeleton goes in.
//
// It stands on the floor, on a ring round the walls (thickened round the ribs), and is held at the corners by
// the box's corners, and by the lid, which bears on the back-right column. Every piece is cut to
// `jb_cavity(clearance, drop = true)`: clear of the walls, ribs, bosses, bumps, knock-outs and screw heads, and of
// the space under each boss and bump, which it would otherwise have to pass on the way in.
//
// What it holds:
//  - The PCB, its underside at z 11.9: on four posts under the power supply's mounting holes and bars on the
//    floor; its long edges in grooves (a ledge under, a lip over: nothing flexes); its right-hand edge in the
//    tab's slot.
//  - The display, glass up under the lid, on a tray under its edges, with rounded nubs in its four holes; and the
//    RFID antenna, on a ring under its coil, located by a wall inside it that it drops over (gaps half way along
//    its long sides for its leads). The two are one platform, joined by a plate between them with a beam on it,
//    and held level by a beam under the display's front edge, on posts; a wall from the floor at the back, right
//    of the ESP32's end; a beam up the display's right-hand end; and the corner columns. Across the antenna's
//    open middle, a bridge, and a ladder whose rungs keep the light pipes apart.
//  - The lever block, on its side, in a pocket: a floor, walls at its ends and a low ridge at its lever side, and
//    its base against a tab as big as itself, with a rail along its top over the block's top edge. Nothing else
//    on the right-hand side, to leave the room for the wiring.
//  - A piezo disc, 27 mm, upright facing the front wall's left-middle entry (knock its membrane out, or pierce
//    it, for the sound): glued by its rim into a recess in a plate.
//
// Shown with the box and the parts; anything the skeleton runs into is shown in magenta. part = "print" gives
// the skeleton alone, the way up it prints (supports needed under the platform); "sweep" shows it with what the
// PCB sweeps through as it slides in.

use <junction_box.scad>
use <modules.scad>
use <layout.scad>
include <pcb_holes.scad>

part = "print";         // "assembly", "print", "check" (just the collisions) or "sweep"
check = -1;             // with part = "check": -1 everything; 0-10 one of layout.scad's parts; 11 the piezo; 12 the lead tails
clearance = 0.3;        // to the box everywhere (fit_test.scad's result goes here)
sweep_clearance = 0.3;  // to what the PCB carries in with it
show_box = true;
show_parts = true;

floor_z = jb_floor_z();
ceil_z = jb_ceiling_z();
pcb = L_pcb(); pcb_bot = pcb[2]; pcb_top = pcb[2] + pcb[3];
pcb_x = [pcb[0][0] - pcb[1][0] / 2, pcb[0][0] + pcb[1][0] / 2];   // -56, 28
pcb_y = [pcb[0][1] - pcb[1][1] / 2, pcb[0][1] + pcb[1][1] / 2];   // -29, 31
ep = L_epaper(); ep_xy = ep[0]; ep_bot = ep[2]; ep_rest = ep_bot - 0.05;   // the display rests on the tray, 0.05 above it in the model
ep_size = epaper_pcb();
ep_x = [ep_xy[0] - ep_size[0] / 2, ep_xy[0] + ep_size[0] / 2];    // -59, 13
ep_y = [ep_xy[1] - ep_size[1] / 2, ep_xy[1] + ep_size[1] / 2];    // -36, -6
tray_z = ep_rest - 2;                                              // 31.25: the tray's underside
ant = L_antenna(); ant_xy = ant[0]; ant_bot = ant[1];
ant_x = [ant_xy[0] - rdm_antenna()[0] / 2, ant_xy[0] + rdm_antenna()[0] / 2];
ant_y = [ant_xy[1] - rdm_antenna()[1] / 2, ant_xy[1] + rdm_antenna()[1] / 2];
ant_iy = [ant_xy[1] - rdm_antenna_inner()[1] / 2, ant_xy[1] + rdm_antenna_inner()[1] / 2];
lev = L_lever(); lev_xy = lev[0]; lev_z = lev[1];
pipes = L_pipes();
wall = jb_wall_floor() / 2;    // [60, 37.5]: the inside of the walls at the floor

rail_w = 8;            // the ring round the walls, at the floor
rail_h = 3.5;
boss = 3;              // round each rib, beyond its clearance
boss_h = 5.5;
bar_w = 5;             // the bars under the PCB, at the floor
bar_h = 3.5;
tail = 2.5;            // below the PCB: its through-hole parts' lead tails and solder reach down this far

plate_z = ant_bot - 0.05 - 2.2;   // 31.2: the platform's underside (the antenna's ring; the display's tray is 0.05 higher)
top_z = ceil_z - 0.4;             // the tops of the beams on the platform, under the lid

// The PCB's edge grooves: a gap of the board's thickness and this, a ledge this far under it, a lip this far over.
groove_gap = 0.15;
groove_ledge = 0.85;
groove_lip = 0.4;
front_strip = [-wall[1] + jb_entry_proud() + 0.5, pcb_y[0] - 0.5];   // between the front's bosses and the PCB: y -33.5 to -29.5

// The lever block's tab: between the power supply's end (x 27.2) and the block's base, 1.4 thick (all there is:
// the block's lever side is 0.3 from the Fault button's nut); the PCB's edge goes 0.7 into it, in a slot.
tab_x = [27.3, 28.7];
lev_len = lever_block()[1]; lev_h = lever_block()[0]; lev_w = lever_block()[2];   // 40 along Y, 29.2 high, 14.8 across

gland_gap = [10, 39];           // the floor's ring is cut away in front of the gland: its nut comes down to 0.75 above the floor
piezo = [-24.5, 27];            // its centre along the front wall (the entry's), and its diameter
piezo_z = floor_z + 0.3 + piezo[1] / 2;    // 17.3: its bottom 0.3 above the floor, its top under the display tray
piezo_t = 0.55;                 // a 27 mm brass disc and its ceramic
piezo_face = -wall[1] + jb_entry_proud() + 0.35;  // its front 0.35 off the entry's boss
piezo_back = piezo_face + piezo_t;                // the bottom of its recess

// The light pipes' runs, across the antenna's middle: [y from, y to] of each, with 0.2 clear; and [x from, x to]
// of them all, with 0.3 clear: the stem's left side to the leg's right.
pipe_y = [for (y = pipes[0]) [y - pipes[3] / 2 - 0.2, y + pipes[3] / 2 + 0.2]];
pipe_x = [pipes[5] - pipes[6] / 2 - 0.3, pipes[1] + pipes[2] / 2 + 0.3];
ladder_z = 33.05;               // the ladder's underside: over the CT (32.7), which passes under it as the PCB slides in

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

// The corners. The back-right one goes up to the lid; the front-right stops under the Stop button's body; the
// front-left goes up to the display's tray. The back-left goes up to the antenna's ring, but the ESP32's end,
// which overhangs the PCB's back edge, sweeps through most of it (y 31 to 35.3, z 22 to 29) as the PCB slides in.
module columns() {
    block([-wall[0] - 2, -56.3], [31.4, wall[1] + 2], [floor_z, ant_bot - 0.05]);
    block([-wall[0] - 2, -50], [31.4, wall[1] + 2], [plate_z, ant_bot - 0.05]);
    block([-wall[0] - 2, -53], [-wall[1] - 2, front_strip[1]], [floor_z, ep_rest]);
    block([53, wall[0] + 2], [30.5, wall[1] + 2], [floor_z, ceil_z - 0.1]);
    block([53, wall[0] + 2], [-wall[1] - 2, -30.5], [floor_z, 27]);
}

// Under the power supply's four mounting holes: a post up to the PCB. (No nub up through it: the PCB slides in
// over them.)
module psu_posts() {
    for (h = pcb_npth()) translate([h[0], h[1], floor_z]) cylinder(d = 7, h = pcb_bot - floor_z, $fn = 32);
}

// Bars on the floor, under the PCB (below its lead tails), joining the posts to the ring.
module floor_bars() {
    n = pcb_npth();
    xr = tab_x[1] - bar_w / 2;     // into the tab
    bar([-wall[0] + 1, -12], [xr, -12]);
    bar([-wall[0] + 1, 10.8], [xr, 10.8]);
    for (h = n) if (h[1] < 0) bar([h[0], -12], [h[0], h[1]]);
    bar([2, 10.8], [2, wall[1] - 1]);
    bar([-12, -wall[1] + 1], [-12, -12]);
}

// The groove along one of the PCB's long edges (s = -1 the front, 1 the back), over x: a wall up from the floor's
// ring, a ledge under the board and a lip over it.
module groove(s, x) {
    w0 = (s < 0 ? pcb_y[0] : pcb_y[1]) + s * groove_gap;     // the groove's back, just outside the board's edge
    // y from a to b, measured inwards (towards the board) from the groove's back
    function ys(a, b) = s < 0 ? [w0 + a, w0 + b] : [w0 - b, w0 - a];
    block(x, ys(-2.3, 0), [floor_z, pcb_top + 1.0]);                                          // the wall
    block(x, ys(-0.01, groove_gap + groove_ledge), [pcb_bot - 2, pcb_bot]);                   // the ledge
    block(x, ys(-0.01, groove_gap + groove_lip), [pcb_top + groove_gap, pcb_top + 1.0]);      // the lip
}
module grooves() {
    groove(-1, [-wall[0] - 1, 9.5]);         // to the gland's nut
    groove(1, [-wall[0] - 1, tab_x[1]]);
}

// The lever block's mount: its pocket, and the tab its base stands against.
//  - The pocket: a floor under the block, out to the right-hand wall's ring; walls at its ends, up to below its
//    lowest wire hole, continuous with the tab; and at its lever side a low ridge, 1.0 off it, sloping up and away
//    (the block's bottom corner swings in over it: see the README).
//  - The tab, 1.4 thick, up to a rail along its top that overhangs the block's top by 2. The PCB's edge goes into a
//    slot in it. At its foot, a wall 6.2 thick under the PCB's edge (below the lead tails) runs on to the floor's
//    ring at the front and the back, 4.5 thick and up to the PCB beyond the block's ends; gussets brace it. Over the power supply the rail widens out to the left (z 34.4 on: the
//    supply's top is at 30.1), making the tab's top an L.
module lever_mount() {
    b0 = lev_xy[0];                      // the block's base
    y0 = lev_xy[1] - lev_len / 2; y1 = lev_xy[1] + lev_len / 2;
    z1 = lev_z + lev_h;                  // its top
    x1 = b0 + lev_w;                     // its far (levers') side
    ew = 2.2;                            // the end walls' thickness
    ey = [y0 - 0.3 - ew, y1 + 0.3 + ew];
    lo = pcb_bot - 0.3;                  // the top of what's under the PCB
    psu_y = [L_psu()[0][1] - psu_pcb()[1] / 2, L_psu()[0][1] + psu_pcb()[1] / 2];
    difference() {
        union() {
            block(tab_x, [y0, ey[1]], [floor_z, z1 + 0.2]);                           // the tab (to the block's front end: the gland's cable)
            block([22.5, tab_x[1]], [pcb_y[0], pcb_y[1] - 1], [floor_z, pcb_bot - tail - 0.3]);   // the low wall, under the PCB
            for (e = [[pcb_y[0], ey[0]], [ey[1], pcb_y[1] - 1]]) block([tab_x[0], b0 + 3], e, [floor_z, lo]);   // and beyond the block's ends
            block([tab_x[0], b0 + 2], ey, [z1 + 0.2, top_z]);                         // the rail
            block([22, tab_x[0] + 0.01], psu_y, [z1 + 0.2, top_z]);                   //   widened over the supply
        }
        block([tab_x[0] - 1, pcb_x[1] + 0.15], [-50, 50], [pcb_bot - 0.1, pcb_top + 0.1]);
    }
    for (y = [ey[0] + 1, y0 + 8, lev_xy[1], y1 - 8, ey[1] - 1, -24, 29]) hull() {   // gussets behind, under the PCB
        block([tab_x[0] - 6, tab_x[0]], [y - 1, y + 1], [floor_z, floor_z + 0.1]);
        block([tab_x[0] - 0.01, tab_x[0]], [y - 1, y + 1], [floor_z, pcb_bot - tail - 0.5]);
    }
    // the pocket's floor, out to the wall, and its end walls
    block([tab_x[0], wall[0] + 2], ey, [floor_z, lev_z]);
    for (e = [[ey[0], y0 - 0.3], [y1 + 0.3, ey[1]]]) block([tab_x[0], x1 + 3.2], e, [floor_z, lev_z + 2.2]);
    // the ridge at its lever side
    translate([0, ey[1], 0]) rotate([90, 0, 0]) linear_extrude(ey[1] - ey[0])
        polygon([[x1 + 1.0, lev_z - 0.01], [x1 + 2.2, lev_z + 1.2], [x1 + 3.2, lev_z + 1.2], [x1 + 3.2, lev_z - 0.01]]);
}

// The platform: the display's tray (a frame under its edges, with nubs in its holes), the antenna's mount, and the
// plate between them.
module platform() {
    translate([ep_xy[0], ep_xy[1], tray_z]) linear_extrude(2) difference() {
        square(ep_size, center = true);
        square(ep_size - [7, 7], center = true);
    }
    block([-wall[0] - 1, ant_x[1]], [ep_y[1] - 3.5, ant_iy[0] + 0.5], [plate_z, ep_rest]);
    for (h = epaper_holes()) translate([ep_xy[0] + h[0], ep_xy[1] + h[1], ep_bot - 0.01]) nub(epaper_hole_d() - 0.1, epaper_pcb_t() + 0.8);
    antenna_mount();
}

// The antenna's ring, under its coil and inside it; on it, inside the coil, a wall that the coil drops over (0.25
// clear), with a lead-in at its top and gaps for the coil's leads half way along both long sides (the back one
// wider, for the light pipes). Across the middle, the bridge, and the ladder (over the CT's path).
module antenna_mount() {
    t = 1.6; c = 0.25;
    ring_top = ant_bot - 0.05; wall_top = ant_bot + rdm_antenna()[2] - 0.35;
    lead_gap = [ant_xy[0] - 5, ant_xy[0] + 5];
    back_gap = [min(lead_gap[0], pipe_x[0]), max(lead_gap[1], pipe_x[1])];
    difference() {   // (clear of the back light pipe's run, which comes within 1.4 of the coil)
        translate([ant_xy[0], ant_xy[1], plate_z]) linear_extrude(ring_top - plate_z) difference() {
            rdm_antenna_outer_2d(); offset(-c - t) rdm_antenna_inner_2d();
        }
        block(pipe_x, pipe_y[1], [0, 40]);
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
    block(bx, [ant_iy[0] + 0.2, pipe_y[0][0] - 2], [plate_z, top_z]);
    // the ladder: two rails along Y either side of the pipes, a rung in front of them and one between them
    rails_x = [[back_gap[0] - 2, back_gap[0]], [back_gap[1], back_gap[1] + 2]];
    for (r = rails_x) block(r, [pipe_y[0][0] - 2, ant_iy[1] - 0.2], [ladder_z, top_z]);
    block([rails_x[0][0], bx[1]], [pipe_y[0][0] - 2, pipe_y[0][0]], [ladder_z, top_z]);
    block([rails_x[0][0], rails_x[1][1]], [pipe_y[0][1], pipe_y[1][0]], [ladder_z, top_z]);
}

// What holds the platform level. Under it: at the front, a beam under the display's front edge, on the
// front-left column, the piezo's plate and a post under the display's right-hand end; at the back, a wall from
// the floor to the antenna's ring, right of the ESP32's end. Over it, under the lid: a beam along the plate
// between the display and the antenna, and one up the display's right-hand end to the front's post.
module platform_beams() {
    block([-53, ep_x[1] - 3], [piezo_back + 0.8, front_strip[1]], [22, tray_z + 0.01]);
    block([7, 10], [-wall[1] - 2, front_strip[1]], [floor_z, ep_rest]);
    block([-27.2, ant_x[1]], [31.4, 33.4], [floor_z, ant_bot - 0.05]);
    block([-wall[0] - 1, ep_x[1] + 2.3], [ep_y[1] + 0.3, ant_y[0] - 0.3], [tray_z, top_z]);
    block([ep_x[1] + 0.3, ep_x[1] + 2.3], [ep_y[0], ep_y[1] + 0.3], [tray_z, top_z]);
    block([7, ep_x[1] + 2.3], [ep_y[0], front_strip[1]], [tray_z, ep_rest]);
}

// The piezo's plate, from the floor to the display's tray, across the front's strip; and cut into it, the disc's
// recess, open towards the entry, its rim a ledge 1.2 wide to glue the disc's edge to. Behind the disc, room for
// it to flex and for its wires' solder joints (1.4 deep), and above the PCB's edge a way through for the wires.
module piezo_holder() {
    c = piezo[0]; R = piezo[1] / 2;
    block([c - R - 2.6, c + R + 2.6], [-wall[1] - 2, front_strip[1]], [floor_z, tray_z + 0.01]);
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

module piezo_disc() {
    color("#c9a227") translate([piezo[0], piezo_face, piezo_z]) rotate([-90, 0, 0]) cylinder(d = piezo[1], h = 0.55, $fn = 96);
}

module skeleton_raw() {
    difference() {
        union() {
            rails(); columns(); psu_posts(); floor_bars(); grooves(); lever_mount(); platform(); platform_beams(); piezo_holder();
        }
        piezo_recess();
    }
}

// What sweeps through as the PCB slides in from the left: the modules on it and the lead tails under it, each
// carried from where it ends up to beyond the left-hand end, grown by c. (Not the antenna lead's plug: that goes
// on after, from below.)
module tails() {
    for (p = pcb_tht()) translate([p[1], p[2], pcb_bot - tail]) cylinder(d = p[3] + 0.4, h = tail, $fn = 16);
}
// A part's silhouette seen from the left, grown by c, carried from its right-hand end, xmax, out past the left.
module swept(xmax, c) {
    rotate([0, -90, 0]) translate([0, 0, -xmax - c]) linear_extrude(150 + xmax + c)
        offset(delta = c) projection() rotate([0, 90, 0]) children();
}
module sweep(c = sweep_clearance) {
    e = L_esp32(); p = L_psu(); r = L_relay(); t = L_ct(); d = L_rdm();
    swept(e[0][0] + esp32_pcb()[0] / 2, c) esp32($solid_envelopes = true);
    swept(p[0][0] + psu_pcb()[0] / 2, c) psu($solid_envelopes = true);
    swept(r[0][0] + srd_body()[1][0], c) relay($solid_envelopes = true);
    swept(t[0][0] + ct_body_x()[1], c) ct($solid_envelopes = true);
    swept(d[0][0] - rdm_board_y()[0], c) translate([d[0][0], d[0][1], pcb_top]) rotate([0, 0, d[1]]) rdm6300($solid_envelopes = true);
    for (p = pcb_tht()) hull() for (dx = [-150, 0])
        translate([p[1] + dx, p[2], pcb_bot - tail - c]) cylinder(d = p[3] + 0.4 + 2 * c, h = tail + c, $fn = 16);
}

module skeleton() {
    // render(): computed properly even in preview, where OpenSCAD can't draw this intersection
    color("#e07b39") render() difference() {
        intersection() { skeleton_raw(); jb_cavity(clearance, drop = true); }
        sweep();
    }
}

// What it mustn't run into, but for the PCB itself (the grooves grip it): the parts, the cable entries' kept-clear
// spaces, the buttons and light pipes, the piezo, and the lead tails under the PCB.
module obstacles() {
    for (i = [0:10]) layout_part(i);
    piezo_disc();
    tails();
}

if (part == "print") {
    skeleton();
} else if (part == "check") {
    color("magenta") render() intersection() {
        skeleton();
        if (check < 0) obstacles(); else if (check <= 10) layout_part(check); else if (check == 11) piezo_disc(); else tails();
    }
} else if (part == "sweep") {
    skeleton();
    color("cyan", 0.3) sweep();
} else {
    skeleton();
    if (show_parts) { layout_contents(); piezo_disc(); }
    if (show_box) %junction_box_base();
    color("magenta") render() intersection() { skeleton(); obstacles(); }
}
