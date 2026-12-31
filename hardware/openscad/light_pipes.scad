// The two light pipes' profiles, laid out flat for laser cutting from 3 mm acrylic (both the same). Their shape
// comes from layout.scad, where they're placed: change them there. Export as DXF or SVG:
//   openscad-nightly -o out/light_pipes.dxf light_pipes.scad
//
// kerf: the laser's beam width. The outline is moved out by half of it, so the parts come out at size. Set it to 0
// if the cutter's software compensates for the kerf itself.

use <layout.scad>

kerf = 0.15;
count = 2;
spacing = 3;  // between the parts

b = [min([for (p = light_pipe_profile()) p[0]]), min([for (p = light_pipe_profile()) p[1]])];
w = max([for (p = light_pipe_profile()) p[0]]) - b[0];

for (i = [0:count - 1]) translate([i * (w + spacing), 0]) offset(delta = kerf / 2) translate(-b) light_pipe_2d();
