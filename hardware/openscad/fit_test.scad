// Test pieces for the frame's fit in a real box: a thin ring the shape of the inside, at the floor or under
// the lid, made with the same clearance the frame will have. Print one, put it in, and feel how it sits at
// the corners; change `clearance` until it's right, then make the frame with that.
//
//  - part = "floor": the bottom 3 mm of the inside, notched round the ribs. Drop it in: it should go down to
//    the floor and not rock or slide.
//  - part = "lid": the top 3 mm under the lid, printed upside down. Press it up into the lid.
//
// Each ring is 3 mm wide; nothing else of the frame is in it.

use <junction_box.scad>

part = "floor";  // "floor" or "lid"
clearance = 0.2;  // gap to the box, all round (mm)
height = 3;
ring_width = 3;
floor_screws = false;  // leave room for screw heads in the floor's screw holes

module slab_of_cavity(z0, z1) {
    intersection() {
        jb_cavity(clearance, floor_screws);
        translate([-100, -100, z0]) cube([200, 200, z1 - z0]);
    }
}

module ring(z0, z1, z_section) {
    difference() {
        slab_of_cavity(z0, z1);
        translate([0, 0, z0 - 1]) linear_extrude(z1 - z0 + 2) offset(delta = -ring_width)
            projection(cut = true) translate([0, 0, -z_section]) jb_cavity(clearance, floor_screws);
    }
}

if (part == "floor") {
    z0 = jb_floor_z() + clearance;
    // section at the top of the ring, where the ribs are least deep, so the ring is the same width all round
    translate([0, 0, -z0]) ring(z0, z0 + height, z0 + height - 0.01);
} else {
    z1 = jb_ceiling_z() - clearance;
    // flipped so the face that meets the lid is on the print bed
    translate([0, 0, z1]) mirror([0, 0, 1]) ring(z1 - height, z1, z1 - height + 0.01);
}

echo(str("Fit test: ", part, ", clearance ", clearance, " mm"));
