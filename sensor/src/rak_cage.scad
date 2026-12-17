// Open cradle for the existing Unify UO150x100x45 solar enclosure.
// Use the compact sensor's unmodified stud tracks, keeper eyes and plate.
fixture = true;
factory_radar = true;
include <sensor_box.scad>
rak_part = "mounted"; // [mounted,cage,box,underside,exploded]
box_floor = 20;
radar_clearance = 80; // through the cage only
radar_projection = 44.65; // illustrative distance from case underside to lens tip
side_pad = [34.315,37];
end_pad = [9,59.315];
pad_d = 19;
web = 10; // M3 x 16 leaves 6 mm above the pad, including the insert setback.
seat_z = box_floor-web;
assert(norm(side_pad)-pad_d/2>radar_clearance/2);

module rak_mounts() {
    for (xy=[side_pad,end_pad]) four(xy) children();
}

// Continuous lower rails and four rounded corner returns. Keep the short
// ends open between the returns, including the offset M8 and antenna.
module rak_returns() {
    intersection() {
        difference() {
            rounded([110,160],15,49);
            translate([0,0,-1]) rounded([101.6,151.6],10.8,52);
            block(-38.5,38.5,-82,82,-1,51);
        }
        // Slope down from the high corners to an open waist.
        for(s=[-1,1]) scale([1,s,1])
            yz_profile(-56,112,[[-1,0],[81,0],[81,49],[58,49],[32,23],[-1,23]]);
    }
}

// Tie each pair of insert seats directly into both side rails. The
// diagonal webs and all guard walls grow from the same flat bed face.
module rak_webs() {
    linear_extrude(box_floor-1.2) difference() {
        union() {
            for (s=[-1,1]) scale([s,1,1])
                translate([41,-65]) square([14,130]);
            for (s=[-1,1]) scale([1,s,1]) {
                hull() for(x=[-9,9]) translate([x,end_pad.y]) circle(d=pad_d);
                for(t=[-1,1]) scale([t,1]) hull() {
                    translate(side_pad) circle(d=pad_d);
                    translate(end_pad) circle(d=pad_d);
                    translate([40,26]) square([12,39]);
                }
            }
        }
        circle(d=radar_clearance,$fn=160);
    }
    rak_mounts() translate([0,0,box_floor-1.2-eps]) cylinder(d=pad_d,h=1.2+eps);
}

module rak_bore() {
    // M3 shank, recessed cap and two short bridging layers.
    translate([0,0,-1]) cylinder(d=3.6,h=box_floor+2);
    translate([0,0,-1]) cylinder(d=8,h=seat_z+1);
    intersection() {
        translate([0,0,seat_z-eps]) cylinder(d=8,h=.2+eps);
        block(-4.1,4.1,-1.8,1.8,seat_z-eps,seat_z+.2);
    }
    block(-1.8,1.8,-1.8,1.8,seat_z-eps,seat_z+.4);
}

module rak_cage() {
    difference() {
        union() {
            side_tracks();
            rak_webs();
            rak_returns();
        }
        rak_mounts() rak_bore();
        translate([47,0,0]) screw_mark();
    }
}

// Reference envelopes only. Keep the user's existing case and radar.
module rak_box() {
    translate([0,0,box_floor]) {
        color("Gainsboro") difference() {
            rounded([100,150],12,34.5);
            translate([0,0,-1]) cylinder(d=71,h=13);
        }
        color("DarkSlateGray") translate([0,0,34.5]) rounded([99,149],12,1);
        color("Ivory") translate([0,0,35.5]) rounded([100,150],12,9.5);
        color("MidnightBlue") translate([0,0,45]) rounded([90,140],5,.1);
        color("SlateGray") translate([0,0,26.65-radar_projection]) {
            cylinder(d=70,h=18.5,$fn=6);
            translate([0,0,18.5]) cylinder(d=52.65,h=8.5);
            translate([0,0,-17]) cylinder(d=47.803,h=17);
            translate([0,0,-17]) resize([36.6,36.6,9.65]) intersection() {
                sphere(r=1);
                translate([-1,-1,-1]) cube([2,2,1]);
            }
        }
    }
}
module rak_screws() {
    color("Silver") rak_mounts() translate([0,0,seat_z]) {
        translate([0,0,-3]) cylinder(d=5.5,h=3);
        cylinder(d=3,h=16);
    }
}
if (rak_part=="cage") rak_cage();
else if (rak_part=="box") rak_box();
else {
    installed = rak_part=="mounted";
    if(installed) translate([-.8,0,0]) mounting_hardware(clamp=true);
    if(installed) { through_pin(); pin_lock(); }
    color("#246966") rak_cage();
    translate([0,0,rak_part=="exploded"?86:0]) rak_box();
    translate([0,0,rak_part=="exploded"?-44:0]) rak_screws();
}
