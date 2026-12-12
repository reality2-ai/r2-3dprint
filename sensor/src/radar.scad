// The lower wall itself is the lens. The flat face is inside, facing
// the bare board. A single convex surface projects outside the housing.
// Source and limits of the fitted section appear in sensor/README.md.
radar_size = 35;
radar_t = 1.2;
radar_pitch = 31;
radar_seat = lens_web + radar_gap;
slot = radar_size/2 + .3;
test_d = 68;
function sag(r) = lens_rise * (1 - (sqrt(1 + profile_fit*pow(r/aperture,2)) - 1)
                                          / (sqrt(1+profile_fit)-1));
assert(lens_rise>0 && lens_web>0 && lens_web<=floor_t && aperture<19);
module lens() {
    rotate_extrude($fn=192,convexity=4)
        polygon(concat([[0,eps],[aperture,eps]],
            [for(i=[72:-1:0]) let(r=aperture*i/72) [r,-sag(r)]]));
}

// The remainder of the enclosure keeps its original 2.4 mm floor.
// A small ramp outside the clear inner face ties it into the rest of the tray.
module lens_recess() {
    translate([0,0,lens_web])
        cylinder(r1=aperture,r2=aperture+floor_t-lens_web+eps,h=floor_t-lens_web+eps,$fn=192);
}

// Triangular lead-ins on the outside of the +/-Y board edges. Both X edges
// are open for the harness. Pull the two fingers apart for removal.
module board_finger() {
    z = radar_seat + radar_t + 0.25;
    translate([-3,0,0]) rotate([90,0,90]) linear_extrude(6)
        polygon([[18.1,lens_web-eps],[20.1,lens_web-eps],[20.1,z+3.5],
                 [18.7,z+3.5],[16.6,z+.9],[16.6,z],[18.1,z]]);
}

module radar_socket() {
    lens();
    for (a=[0:90:270]) rotate([0,0,a]) {
        block(14,20,14,20,floor_t-eps,radar_seat);
        block(slot,20,14,20,radar_seat-eps,radar_seat+4);
        block(14,20,slot,20,radar_seat-eps,radar_seat+4);
    }
    for (a=[0,180]) rotate([0,0,a]) board_finger();
}

module radar_test() {
    difference() {
        cylinder(d=test_d,h=floor_t,$fn=128);
        lens_recess();
    }
    radar_socket();
}

module radar_unit() {
    color("#276f99") translate([0,0,radar_seat]) difference() {
        translate([-radar_size/2,-radar_size/2,0]) cube([radar_size,radar_size,radar_t]);
        four([radar_pitch/2,radar_pitch/2]) translate([0,0,-1]) cylinder(d=2.6,h=3);
    }
}
