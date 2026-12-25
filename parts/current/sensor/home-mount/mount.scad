// One-piece flat-backed home timber mount. Millimetres, in the current case coordinates.
// +Z is up; the box lowers onto the two rails from above.
fixture = true;
include <../src/sensor_box.scad>

view = "print"; // [print,fitted,assembly]
slide_gap = 0.4; // Per side in the 20 mm head and 13 mm throat.
plate_back = -91;
plate_front = -86;
bottom = -3;
top = 55;
// Four 5 mm clearance holes for 4 mm pan-head wood screws.
screw_y = [-20,20];
screw_z = [18,43];
// Keeper axis shared with the case eyes: through_pin() in ../src/mount.scad.
pin_x = -82;
// Half width of the keeper bore: 0.8 mm fore-aft clearance each side
// of a 6 mm pin, matching the slider heads' available travel.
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
    along_x(plate_front-.2,-62.7-(plate_front-.2),[[-neck/2,bottom],[neck/2,bottom],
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
    difference() {
        union() {
            // Continuous flat rear face against upright timber. Extended
            // slider roots leave the keeper pin clear of the timber.
            block(plate_back,plate_front,-49,49,bottom,top);
            for(s=[-1,1]) translate([0,s*rail_pitch/2,0]) slider();
        }
        for(y=screw_y,z=screw_z)
            translate([plate_back-1,y,z]) rotate([0,90,0])
                cylinder(d=5,h=plate_front-plate_back+2,$fn=64);
        keeper_bore();
    }
}

if(view=="print") translate([-plate_back,0,-bottom]) home_mount();
else home_mount();
if(view=="assembly") {
    %import("../keyed/stl/B16.stl");
    %block(plate_back-25,plate_back,-50,50,-30,100);
}
