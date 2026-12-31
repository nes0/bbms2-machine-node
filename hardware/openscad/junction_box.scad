// Spelsberg i16-L junction box (M-333-916-01): a model of the inside, accurate enough to fit a frame to, and an
// outside detailed enough to place a window in the lid: the undercut below the rim, and the lid's recesses.
// Not for printing.
//
// Source: Spelsberg's DXF of the dimension sheet, reference/enclosure/*_ADXF_V1.dxf, at 1:1. Figures marked
// "DXF" are read from its geometry to 0.01 mm; "scaled" ones are approximate. The DXF has the moulding's
// nominal sizes: a real box can differ by a few tenths of a millimetre, so check a test print in a real one
// (fit_test.scad) before trusting a tight fit.
//
// Origin: the centre of the underside of the base (the bottom of its 2 mm skirt). X along the box (130), Y
// across it (85), Z up. The lugs are on the X ends; the floor's knock-outs on the -Y side, the lid's triangle on
// the -Y edge and its label recess at the -X, +Y corner (the DXF's interior view and top view are assumed to be
// drawn the same way round).
//
// For a frame: `jb_cavity(clearance)` is the space inside the box that's clear of the walls, ribs, entry
// inserts and bumps, with all of them grown by `clearance`. A frame made as
// `intersection() { my_frame(); jb_cavity(0.2); }` keeps 0.2 mm off the box everywhere.
//
// Used by layout.scad and fit_test.scad through `use <junction_box.scad>`. On its own it shows the box.

show_lid = true;
lid_lift = 30;  // how far the lid is lifted off, to see inside; 0 to close it
cut_away = false;  // cut away the front (-Y) half, to see the walls from inside
show_cavity = false;  // the space a frame can use, as a ghost

$fn = 64;

// --- Heights (DXF, section A-A and the end view) ----------------------------------------------------------

function jb_floor_z() = 3.5;  // the floor inside: 1.5 mm thick, on a 2 mm skirt
function jb_wall_top_z() = 27.8;  // where the base's inside wall ends
function jb_rim_z() = 28.0;  // the joint between base and lid
function jb_lid_wall_z() = 28.1;  // where the lid's inside wall starts
function jb_lid_wall_top_z() = 35.72;  // where the lid's inside wall meets the fillet to its ceiling
function jb_ceiling_z() = 36.0;  // the underside of the lid: 32.5 above the floor
function jb_height() = 37.5;
function jb_inner_top() = jb_ceiling_z();  // (the name layout.scad used)

// --- Plan sizes ------------------------------------------------------------------------------------------

function jb_outer() = [130, 85];  // DXF
function jb_outer_r() = 9.5;  // DXF
function jb_overall_length() = 149;  // across the lugs (DXF)

// The undercut: the base's outside walls are set back under the rim (DXF: the long side, the section, and the
// interior view's hidden lines). Full size only in a band at the top of the base; below it the walls are 3.5 mm in.
function jb_recess() = [123, 78];  // the outside of the walls below the rim
function jb_recess_r() = 6;
function jb_flange_z() = [26.44, 26.94];  // the rim's underside slopes out from the recess to full size here
function jb_skirt() = [122, 77];  // the skirt the base stands on, z 0 to 2 (scaled)
function jb_skirt_r() = 5.5;

// The lid's outside (DXF: top view and long side). The top edge is rounded, radius 2; the flat top inside it.
function jb_lid_edge_r() = 2;
function jb_lid_flat() = [126, 81];  // the flat of the top
function jb_lid_flat_r() = 7.5;
// Recessed into the top, 0.3 deep: a strip down the middle, widening to a triangle at the front edge (with the
// maker's marks in it), and a label recess (its depth isn't in the DXF: assumed the same).
function jb_lid_recess_depth() = 0.3;
function jb_lid_strip_w() = 8.0;
function jb_lid_triangle() = [[-4, -21], [4, -21], [24.55, -41.55], [-24.55, -41.55]];
function jb_lid_label() = [[-59.0, 18.2], [-34.7, 36.5]];  // corners; radius 1
// Two notches in the lid's skirt on each long side, for prising it off: 9 wide at the joint, 7 at the top, 1 high
// (DXF); their depth into the lid is a guess. Shown on the front side; assumed on the back too.
function jb_lid_notch_x() = 50;
function jb_lid_notch_depth() = 1.0;

// The base's inside wall: hardly tapered (0.21 mm a side over its height). Corner radius grows with it. (DXF)
function jb_wall_floor() = [120.0, 75.0];
function jb_wall_floor_r() = 4.213;
function jb_wall_top() = [120.428, 75.424];
function jb_wall_top_r() = 4.422;

// The lid's inside wall: tapers in by 0.53 mm a side, corner radius 4.5. Across the box from the DXF's
// section; along it the section doesn't show, so the same taper is assumed.
function jb_lid_wall_bottom() = [120.0, 75.0];
function jb_lid_wall_top() = [120.0 - 1.06, 73.94];
function jb_lid_wall_r() = 4.5;

// The base's inside wall at height z: its size and corner radius.
function jb_wall_t(z) = min(max((z - jb_floor_z()) / (jb_wall_top_z() - jb_floor_z()), 0), 1);
function jb_wall_at(z) = jb_wall_floor() + jb_wall_t(z) * (jb_wall_top() - jb_wall_floor());
function jb_wall_r_at(z) = jb_wall_floor_r() + jb_wall_t(z) * (jb_wall_top_r() - jb_wall_floor_r());
// The centres of the inside corners' arcs at height z: a frame's corners go round these.
function jb_corner_centres(z) = let(h = jb_wall_at(z) / 2 - [1, 1] * jb_wall_r_at(z))
    [for (sx = [-1, 1], sy = [-1, 1]) [sx * h[0], sy * h[1]]];

// --- Ribs (DXF) -------------------------------------------------------------------------------------------
// Eight triangular ribs: 4.09 mm out from the wall at the floor, nothing at the top of the wall. 1.5 mm thick
// at the floor, 1.0 at the top (modelled 1.5 all the way). Two on each end wall, two on each long wall.

function jb_rib_depth() = 4.09;
function jb_rib_t() = 1.5;
function jb_end_rib_y() = [-11.0, 11.0];  // on the end walls (X = ±60)
function jb_side_rib_x() = [-12.25, 12.25];  // on the long walls (Y = ±37.5)
function jb_rib_depth_at(z) = jb_rib_depth() * (1 - jb_wall_t(z));
// The space between the ribs' edges at height z: what a rectangle has, unless it's notched round them.
function jb_clear_at(z) = jb_wall_at(z) - 2 * [1, 1] * jb_rib_depth_at(z);

// --- Cable entries ----------------------------------------------------------------------------------------
// Membrane inserts, centred 16.25 above the underside (DXF). Each is [x, y, direction the wall faces, outside
// diameter of the ring outside (scaled)]. Inside, every one stands proud of the wall as a boss, the same for
// both sizes: 12 across, 3.5 proud (measured on a box; the DXF's two shallow rings, radius 5.95 by 0.86 and 4.0
// by 1.96, understate it).

function jb_entry_z() = 16.25;
function jb_entries() = concat(
    [for (s = [-1, 1], e = [[-44.8, 17], [-24.5, 20], [0, 20], [24.5, 20], [44.8, 17]])
        [e[0], s * jb_recess()[1] / 2, s > 0 ? 90 : 270, e[1]]],
    [for (s = [-1, 1], e = [[-20.5, 17], [0, 20], [20.5, 17]])
        [s * jb_recess()[0] / 2, e[0], s > 0 ? 0 : 180, e[1]]]
);
function jb_entry_rings() = [[6.0, 3.5]];  // [radius, how far proud of the wall]
function jb_entry_proud() = max([for (r = jb_entry_rings()) r[1]]);

// --- Small things (DXF) -----------------------------------------------------------------------------------

// Bumps on the walls, low down: 0.75 mm proud, from z 5.0 to 9.3. Each is [x, y, direction the wall faces, width].
function jb_bump_z() = [5.04, 9.30];
function jb_bump_proud() = 0.75;
function jb_bumps() = concat(
    [for (s = [-1, 1], x = [-52.4, -37.0, 37.0, 52.4]) [x, s * 37.5, s > 0 ? 90 : 270, 3.4]],
    [for (s = [-1, 1], y = [-29.5, 29.5]) [s * 60.0, y, s > 0 ? 0 : 180, 4.0]]
);

// Screw holes through the floor in two opposite corners: ⌀3.6, with a shallow ⌀5 rim. Flush with the floor,
// but the head of a screw in one stands up from it, if the box is screwed down that way and not by its lugs.
function jb_floor_screws() = [[-54.7, 32.2], [54.7, -32.2]];
function jb_screw_head() = [8, 3];  // the room to leave for a screw head: diameter, height (a guess)

// Knock-outs in the floor: rings ⌀14 round a ⌀7 boss, a little raised (height scaled).
function jb_knockouts() = [for (x = [-24.5, 0, 24.5]) [x, -21]];
function jb_knockout_h() = 1.0;

// The lugs, one on each end: 19 wide, a slot 5 wide centred 68.5 from the middle (DXF: 137 between slots).
function jb_lug_slot_x() = 137 / 2;

// --- Model ------------------------------------------------------------------------------------------------

module jb_rounded_box(size, r, h) {
    linear_extrude(h) offset(r) square([size[0] - 2 * r, size[1] - 2 * r], center = true);
}

module jb_slab(size, r, z) {
    translate([0, 0, z]) jb_rounded_box(size, r, 0.01);
}

// Inside the walls, base and lid, shrunk by c: no ribs or anything else yet.
module jb_inside(c = 0) {
    hull() {
        jb_slab(jb_wall_floor() - 2 * [c, c], jb_wall_floor_r() - c, jb_floor_z() + c);
        jb_slab(jb_wall_top() - 2 * [c, c], jb_wall_top_r() - c, jb_wall_top_z());
    }
    hull() {
        jb_slab(jb_lid_wall_bottom() - 2 * [c, c], jb_lid_wall_r() - c, jb_wall_top_z());
        jb_slab(jb_lid_wall_top() - 2 * [c, c], jb_lid_wall_r() - c, jb_lid_wall_top_z());
        jb_slab(jb_lid_wall_top() - 2 * [c + 0.3, c + 0.3], jb_lid_wall_r() - c - 0.3, jb_ceiling_z() - c - 0.01);
    }
}

// The rib's profile, in the plane across the wall: u from the wall inwards, v up. Grown by c.
module jb_rib_profile(c = 0) {
    offset(delta = c) polygon([
        [-2, jb_floor_z() - 1], [jb_rib_depth(), jb_floor_z() - 1], [jb_rib_depth(), jb_floor_z()],
        [-(jb_wall_top()[1] - jb_wall_floor()[1]) / 2, jb_wall_top_z()], [-2, jb_wall_top_z()],
    ]);
}

// A thing standing out from a wall: placed at the wall's face, at (x, y, z), facing `angle`; built with +X
// pointing into the wall and -X into the box.
module jb_on_wall(x, y, angle, z) {
    translate([x, y, z]) rotate([0, 0, angle]) children();
}

// Everything that stands out from the walls and floor, grown by c. drop: each entry's boss and each bump carried
// on down to the floor, for a frame that has to be lowered in past them (the ribs taper to nothing at the top, so
// they're no obstacle to that). open: entries with their insert taken out (for a gland), each as a point near
// it, such as its centre on the inside of the wall: no boss there.
module jb_drop(on) { if (on) hull() { children(); translate([0, 0, -30]) children(); } else children(); }
module jb_obstacles(c = 0, floor_screws = true, drop = false, open = []) {
    w = jb_wall_floor() / 2;
    t = jb_rib_t() + 2 * c;
    // ribs
    for (s = [-1, 1], y = jb_end_rib_y())
        translate([s * w[0], y, 0]) rotate([0, 0, s > 0 ? 0 : 180])
            rotate([90, 0, 0]) linear_extrude(t, center = true) mirror([1, 0]) jb_rib_profile(c);
    for (s = [-1, 1], x = jb_side_rib_x())
        translate([x, s * w[1], 0]) rotate([0, 0, s > 0 ? 90 : 270])
            rotate([90, 0, 0]) linear_extrude(t, center = true) mirror([1, 0]) jb_rib_profile(c);
    // the entry inserts' rings, inside
    for (e = jb_entries()) if (len([for (o = open) if (norm([e[0] - o[0], e[1] - o[1]]) < 3) 1]) == 0) {
        face = e[2] == 90 || e[2] == 270 ? [e[0], (e[1] > 0 ? 1 : -1) * w[1]] : [(e[0] > 0 ? 1 : -1) * w[0], e[1]];
        for (ring = jb_entry_rings()) jb_drop(drop) jb_on_wall(face[0], face[1], e[2], jb_entry_z())
            translate([-ring[1] - c, 0, 0]) rotate([0, 90, 0]) cylinder(r = ring[0] + c, h = ring[1] + c + 2);
    }
    // bumps
    for (b = jb_bumps())
        jb_drop(drop) jb_on_wall(b[0], b[1], b[2], 0)
            translate([-jb_bump_proud() - c, -b[3] / 2 - c, jb_bump_z()[0] - c])
                cube([jb_bump_proud() + c + 2, b[3] + 2 * c, jb_bump_z()[1] - jb_bump_z()[0] + 2 * c]);
    // knock-outs
    for (k = jb_knockouts())
        translate([k[0], k[1], jb_floor_z() - 1]) cylinder(d = 14 + 2 * c, h = 1 + jb_knockout_h() + c);
    // room for screw heads
    if (floor_screws)
        for (p = jb_floor_screws())
            translate([p[0], p[1], jb_floor_z() - 1]) cylinder(d = jb_screw_head()[0] + 2 * c, h = 1 + jb_screw_head()[1] + c);
}

// The space a frame can use: inside the box, clear of everything, with `clearance` all round.
// floor_screws: leave room for screw heads in the floor's two screw holes. drop: only what can be lowered into
// place from above, past the entries' bosses and the bumps (see jb_obstacles).
module jb_cavity(clearance = 0, floor_screws = true, drop = false, open = []) {
    difference() {
        jb_inside(clearance);
        jb_obstacles(clearance, floor_screws, drop, open);
    }
}

module jb_lug() {
    l = (jb_overall_length() - jb_outer()[0]) / 2;
    difference() {
        translate([jb_outer()[0] / 2 - 5, -19 / 2, 0]) cube([l + 5, 19, 5]);
        hull() for (dx = [-1.5, 1.5]) translate([jb_lug_slot_x() + dx, 0, -1]) cylinder(d = 5, h = 7);
    }
}

// The base's outside: the skirt, the walls set back under the rim, the rim's sloping underside, and the rim.
module jb_base_body() {
    jb_rounded_box(jb_skirt(), jb_skirt_r(), 2.01);
    translate([0, 0, 2]) jb_rounded_box(jb_recess(), jb_recess_r(), jb_flange_z()[0] - 2 + 0.01);
    hull() {
        jb_slab(jb_recess(), jb_recess_r(), jb_flange_z()[0]);
        jb_slab(jb_outer(), jb_outer_r(), jb_flange_z()[1]);
    }
    translate([0, 0, jb_flange_z()[1]]) jb_rounded_box(jb_outer(), jb_outer_r(), jb_rim_z() - jb_flange_z()[1]);
}

module junction_box_base() {
    color("#d8d8d0") {
        difference() {
            union() {
                jb_base_body();
                jb_lug();
                mirror([1, 0, 0]) jb_lug();
            }
            intersection() {
                jb_inside();
                translate([0, 0, jb_floor_z() - 1]) jb_rounded_box(jb_outer(), jb_outer_r(), jb_wall_top_z() - jb_floor_z() + 1);
            }
            translate([0, 0, jb_wall_top_z() - 0.01]) jb_rounded_box(jb_wall_top(), jb_wall_top_r(), 1);
            for (e = jb_entries())
                translate([e[0], e[1], jb_entry_z()]) rotate([0, 0, e[2]]) rotate([0, 90, 0])
                    cylinder(d = e[3], h = 12, center = true);
            for (p = jb_floor_screws()) translate([p[0], p[1], -1]) cylinder(d = 3.6, h = 10);
        }
        intersection() {
            jb_obstacles(0, floor_screws = false);
            jb_rounded_box(jb_recess(), jb_recess_r(), jb_wall_top_z());
        }
    }
    jb_entry_membranes();
}

// The entries' membranes, at the outside face of the wall: where a cable comes through.
module jb_entry_membranes() {
    color("#606060") for (e = jb_entries())
        translate([e[0], e[1], jb_entry_z()]) rotate([0, 0, e[2]]) rotate([0, 90, 0])
            translate([0, 0, -3]) difference() {
                cylinder(d = e[3], h = 3);
                translate([0, 0, 1]) cylinder(d = e[3] - 4, h = 3);
            }
}

// The lid's recesses, as a 2D outline: what a window in the lid has to fit round.
module jb_lid_recesses_2d() {
    translate([-jb_lid_strip_w() / 2, -21]) square([jb_lid_strip_w(), jb_outer()[1] / 2 + 21 + 1]);
    polygon(jb_lid_triangle());
    l = jb_lid_label();
    translate(l[0] + [1, 1]) offset(1) square(l[1] - l[0] - [2, 2]);
}

// The flat of the lid's top, as a 2D outline: a window should stay inside it, clear of the rounded edge.
module jb_lid_flat_2d() {
    offset(jb_lid_flat_r()) square(jb_lid_flat() - 2 * [1, 1] * jb_lid_flat_r(), center = true);
}

module jb_lid_body() {
    r = jb_lid_edge_r();
    hull() {
        jb_slab(jb_outer(), jb_outer_r(), jb_rim_z());
        for (a = [0:15:90]) let(d = r * (1 - cos(a)))
            jb_slab(jb_outer() - 2 * [d, d], jb_outer_r() - d, jb_height() - r + r * sin(a) - 0.01);
    }
}

module junction_box_lid() {
    color("#e4e4dc") difference() {
        jb_lid_body();
        jb_inside();
        translate([0, 0, jb_height() - jb_lid_recess_depth()]) linear_extrude(1) jb_lid_recesses_2d();
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * jb_lid_notch_x(), sy * jb_outer()[1] / 2, 0]) rotate([90, 0, 0])
                linear_extrude(2 * jb_lid_notch_depth(), center = true)
                    polygon([[-4.5, jb_rim_z() - 0.01], [4.5, jb_rim_z() - 0.01], [3.5, jb_rim_z() + 1], [-3.5, jb_rim_z() + 1]]);
    }
}

module junction_box(lid = true, lift = 0) {
    junction_box_base();
    if (lid) translate([0, 0, lift]) junction_box_lid();
}

module jb_cut(on = true) {
    if (on) difference() {
        children();
        translate([-100, -100, -10]) cube([200, 100, 100]);
    }
    else children();
}

jb_cut(cut_away) junction_box(show_lid, lid_lift);
if (show_cavity) %jb_cavity();
