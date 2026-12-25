// One-piece home pole mount. Millimetres, in the current case coordinates.
// +Z is up; the box lowers onto the two rails from above.
fixture = true;
include <../src/sensor_box.scad>

view = "print"; // [print,fitted,assembly]
slide_gap = 0.4; // Per side in the 20 mm head and 13 mm throat.
plate_back = -80;
plate_front = -75;
bottom = -3;
top = 55;
saddle_angle = 30;
saddle_half = 38;
// Strap centres above the case-bottom datum. The lower strap sits above the
// keeper bore so that the pin and the strap never cross.
strap_z = [21,43];
// Keeper axis shared with the case eyes: through_pin() in ../src/mount.scad.
pin_x = -82;
// Half width of the keeper bore. A 6 mm pin, 0.5 mm running clearance as in
// the 7 mm case eyes, less than the 0.8 mm fore-aft play of the slider heads.
pin_half = 3.8;

// Extrude a polygon in YZ along X, using the case coordinate convention.
module along_x(x, depth, points) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(depth) polygon(points);
}

module slider() {
    head = head_slot - 2*slide_gap;
    neck = shaft_slot - 2*slide_gap;
    flat = stop_flat - 2*slide_gap - .4;
    rise = (head-flat)/2*tan(60);
    // The full head runs inside the existing rounded 8.3 mm deep pocket.
    intersection() {
        translate([-59.65,0,bottom])
            rounded([7.5,head],.65,track_seat-bottom);
        along_x(-65,11,[[-head/2,bottom],[head/2,bottom],
            [head/2,track_seat-rise],[flat/2,track_seat],
            [-flat/2,track_seat],[-head/2,track_seat-rise]]);
    }
    // Stop the stem below the separate 45 degree throat roof.
    along_x(plate_front-.2,12.5,[[-neck/2,bottom],[neck/2,bottom],
        [neck/2,shaft_top-shaft_rise-slide_gap],
        [shaft_flat/2-slide_gap,shaft_top-slide_gap],
        [-shaft_flat/2+slide_gap,shaft_top-slide_gap],
        [-neck/2,shaft_top-shaft_rise-slide_gap]]);
    // Broad root, ending before the outside face of the case track.
    translate([0,0,bottom]) linear_extrude(44-bottom)
        polygon([[plate_front-.2,-9],[plate_front-.2,9],
                 [-69.5,neck/2],[-69.5,-neck/2]]);
}

// A 6 mm keeper pin or M6 bolt passes through both case eyes and this bore.
// The flat roof sits 0.8 mm above the pin and stops the box lifting. Its
// 4.8 mm bridge and 45 degree corners print without support in the saved
// upright orientation. The extra depth below allows for a low-seated box.
module keeper_bore() {
    translate([pin_x,0,lock_z]) rotate([90,0,0]) linear_extrude(110,center=true)
        polygon([[-pin_half,-4.5],[pin_half,-4.5],[pin_half,2.4],
                 [2.4,pin_half],[-2.4,pin_half],[-pin_half,2.4]]);
}

module home_mount() {
    module strap_relief(advance) {
        polygon([[-115,0],[plate_back+advance,0],
            [plate_back-saddle_half*tan(saddle_angle)+advance,saddle_half],
            [plate_back-saddle_half*tan(saddle_angle)+advance,42],[-115,42]]);
    }
    difference() {
        union() {
            block(plate_back,plate_front,-49,49,bottom,top);
            // The keeper bore removes 1.8 mm from the back of the plate.
            // Restore the section in front, between the plate and the tracks.
            rotate([90,0,0]) linear_extrude(98,center=true)
                polygon([[plate_front-.1,bottom],[plate_front+2,bottom],
                         [plate_front+2,10.5],[plate_front-.1,12.6]]);
            for(s=[-1,1]) {
                translate([0,s*rail_pitch/2,0]) slider();
                // A 120 degree V contacts a nominal 100 mm round pole at
                // Y=+/-25. The two outer flats also sit on a square post.
                scale([1,s,1]) translate([0,0,bottom])
                    linear_extrude(top-bottom)
                        polygon([[plate_back+.2,12],[plate_back+.2,41],
                            [plate_back-saddle_half*tan(saddle_angle),41],
                            [plate_back-saddle_half*tan(saddle_angle),saddle_half],
                            [plate_back-12*tan(saddle_angle),12]]);
            }
        }
        // Two independent straps, up to 12 mm wide and 2.5 mm thick.
        // 45 degree slot roofs print without support in the saved orientation.
        for(y=[-20,20],z=strap_z) translate([0,y,z])
            along_x(-110,40,[[-2,-7],[2,-7],[2,5],[0,7],[-2,5]]);
        // Recess the saddle contact faces 4 mm at both strap levels. This
        // prevents the pole pinching the strap where it passes behind a rib.
        // Restore each face over a 4 mm rise: a support-free 45 degree roof.
        for(s=[-1,1],z=strap_z) scale([1,s,1]) {
            translate([0,0,z-7]) linear_extrude(10) strap_relief(4);
            hull() {
                translate([0,0,z+3-.01]) linear_extrude(.01) strap_relief(4);
                translate([0,0,z+7]) linear_extrude(.01) strap_relief(0);
            }
        }
        keeper_bore();
    }
}

if(view=="print") translate([80,0,-bottom]) home_mount();
else home_mount();
if(view=="assembly") {
    %import("../keyed/stl/B16.stl");
    %translate([plate_back-50/cos(saddle_angle),0,-30]) cylinder(r=50,h=130);
}
