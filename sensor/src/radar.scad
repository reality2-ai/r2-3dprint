// The lower wall itself is the lens. The flat face is inside, facing
// the bare board. The exposed convex surface sits inside a flared recess.
// Source and limits of the fitted section appear in sensor/README.md.
radar_size = 35;
radar_t = 1.2;
radar_pitch = 31;
lens_shoulder = lens_rise;  // crown and surrounding floor share the Z=0 bed plane
lens_face = lens_shoulder + lens_web;
radar_seat = lens_face + radar_gap;
mouth_r = aperture + lens_shoulder; // 45 degree flare to the bed
ramp_r = mouth_r + floor_t*sqrt(2); // offset by floor thickness normal to slope
slot = radar_size/2 + .3;
socket_r = aperture + 1.8;
clip_start = 10.5;
clip_width = 2.75;
test_d = 68;
function sag(r) = lens_rise * (1 - (sqrt(1 + profile_fit*pow(r/aperture,2)) - 1)
                                          / (sqrt(1+profile_fit)-1));
assert(lens_rise>0 && lens_web>0 && lens_web<=floor_t && aperture<19);
assert(ramp_r < test_d/2);

// Carve from below after joining the floor, raised seat and guide roots.
// The exposed curve runs straight into a flared mouth with no cover.
module lens_recess() {
    rotate_extrude($fn=192,convexity=4)
        polygon(concat([[0,-eps],[mouth_r+eps,-eps]],
            [for(i=[72:-1:0]) let(r=aperture*i/72) [r,lens_shoulder-sag(r)]]));
}

// Keep the flexures outside the continuous tube, clear of the corner guides.
// The two X edges above the seat remain open for the harness.
module board_finger() {
    z = radar_seat + radar_t + 0.25;
    assert(norm([clip_start,18.1]) > socket_r+.75 && clip_start+clip_width <= 14-.75);
    translate([clip_start,0,0]) rotate([90,0,90]) linear_extrude(clip_width)
        polygon([[18.1,floor_t-eps],[20.1,floor_t-eps],[20.1,z+3.5],
                 [18.7,z+3.5],[16.6,z+.9],[16.6,z],[18.1,z]]);
}

module radar_socket() {
    translate([0,0,floor_t-eps])
        cylinder(r1=ramp_r-floor_t+eps,r2=ramp_r-lens_face,
                 h=lens_face-floor_t+eps,$fn=192);
    // Enclose the air path right up to the seat. Extend the wall down
    // into the sloping shoulder so it starts on solid material.
    difference() {
        translate([0,0,lens_face-1]) cylinder(r=socket_r,h=radar_gap+1,$fn=192);
        translate([0,0,lens_face-1-eps]) cylinder(r=aperture,h=radar_gap+1+2*eps,$fn=192);
    }
    for (a=[0:90:270]) rotate([0,0,a]) {
        block(14,20,14,20,floor_t-eps,radar_seat);
        block(slot,20,14,20,radar_seat-eps,radar_seat+4);
        block(14,20,slot,20,radar_seat-eps,radar_seat+4);
    }
    for (a=[0,180]) rotate([0,0,a]) board_finger();
}

module radar_test() {
    difference() {
        union() {
            cylinder(d=test_d,h=floor_t,$fn=128);
            radar_socket();
        }
        lens_recess();
    }
}

module radar_unit() {
    color("#276f99") translate([0,0,radar_seat]) difference() {
        translate([-radar_size/2,-radar_size/2,0]) cube([radar_size,radar_size,radar_t]);
        four([radar_pitch/2,radar_pitch/2]) translate([0,0,-1]) cylinder(d=2.6,h=3);
    }
}
