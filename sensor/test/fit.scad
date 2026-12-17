// Open in OpenSCAD for an exploded preview. The translucent block reserves
// the whole taped pack. The PCB gauge overestimates its corners and waist.
fixture = true;
include <../src/sensor_box.scad>
cells = 3; // [2,3]
lift = 80;

module board() {
    translate([0,0,seat]) linear_extrude(board_t)
        difference() {
            intersection() {
                square([87,137],center=true);
                rotate(45) square(100*sqrt(2),center=true);
            }
            // B14 and B16 non-plated holes, independent of the shell posts.
            for (x=[6,81], y=[20,117]) translate([x-43.5,68.5-y]) circle(d=3.2);
        }
}

module pack() {
    width = cells==3 ? 61.5 : 41.5;
    translate([-width/2,-17.2-36,pcb_top]) cube([width,72,21.7+0.8]);
}

// From the top, install the bare radar board before lowering the main PCB.
assembly(3*lift);
translate([0,0,2*lift]) {
    color("SeaGreen") board();
    color("Orange",0.75) pack();
}
translate([0,0,lift]) radar_unit();
