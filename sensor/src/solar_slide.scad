// Compact only. X is the direction of travel. The four side sockets
// terminate outside the dry wall and below the removable skirt.
// Match all four receiver outlines. Keep a 0.75 mm reveal before
// the end-wall tangent even at the bottom of the draft.
slide_outer = body.x/2-corner-.75;
slide_span = 8;
slide_stop = 2.5;
slide_inner = slide_outer-slide_span-slide_stop;
slide_x = [-slide_outer+slide_stop,slide_outer-slide_span];
slide_lock_x = (slide_outer+slide_inner)/2;
slide_leg_w = slide_outer-slide_inner-.5;
slide_key_w = slide_span-.4;
assert(slide_inner>=32.75, "Leave clearance for the Ø24 couplings");
module yz_profile(x,span,points) {
    translate([x,0,0]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(span) polygon(points);
}
module slide_sockets() {
    for(s=[-1,1], x=slide_x) scale([s,s,1]) {
        // Carry the entire foot down the flat of the wall.
        hull() {
            block(x-slide_stop,x+slide_span,76.1,77,10,60);
            block(x-slide_stop,x+slide_span,79.5,88.5,25,62);
        }
    }
}
module slide_cuts() {
    for(s=[-1,1]) scale([s,s,1]) {
        for(x=slide_x) yz_profile(x,16,[[80.5,29],[84.4,29],[84.4,38],
            [90,38],[90,54.5],[80.5,45]]);
        // Blind tapped stop above one socket. No bore into the box.
        translate([slide_lock_x,89,57.5]) rotate([-90,0,0]) blind_pilot(0,9);
    }
}

// Print local +Y down. The two lower slides enter from opposite directions
// to pass the bulkheads. Both upper lips still accept the carrier from +X.
shelf_t = 6;
shelf_gap = 3; // lowest surface of the shelf above the closed lid
deck_z = height+lid_t+shelf_gap+shelf_t;
deck_t = 12;
deck_rise = deck_z+deck_t-(height+lid_t);
// Recess both horizontal M3 x 16 heads into the bed face. Their tips stay
// at |Y| = 81. The lower head follows the shank through 1 mm of seating travel.
lock_seat = 97;
module lock_pocket(x,z,travel=0) {
    hull() for(dz=[0,-travel])
        translate([x,lock_seat,z+dz]) rotate([-90,0,0]) cylinder(d=6.6,h=2+eps);
}
module solar_shoe(screws=true) {
    difference() {
        union() {
            // Close the 0.5 mm running gap only at the lock screw.
            if (screws) translate([slide_lock_x,88.5,57.5]) rotate([-90,0,0]) cylinder(d=8,h=1);
            // Each centred 88 mm rail captures one deck edge. The flat underside
            // bears on the shelf before the inclined faces can cam apart.
            translate([0,0,deck_z]) yz_profile(-44,88,
                [[88.4,-1],[99,-1],[99,14],[81.2,14],
                 [81.2,10],[84.8,10],[88.4,6.4]]);
            // The 6 mm shelf ends flush with the 88 mm upper keeper.
            // Bevel the lower edge without changing the carrier seat.
            translate([0,0,deck_z]) yz_profile(-44,88,
                [[81.2,0],[81.2,1.5-shelf_t],[82.7,-shelf_t],
                 [99,-shelf_t],[99,0]]);
            for(x=slide_x) {
                // Keep both legs centred on their receivers. Only the
                // sliding keys need to be offset to clear the stops.
                leg = (x<0 ? -1 : 1)*slide_lock_x - slide_leg_w/2;
                w=slide_leg_w;
                yz_profile(x,slide_key_w,[[80.9,32.8],[84.1,38.5],[90,38.5],[90,53.8],[80.9,44.7]]);
                // Rounded foot and wide shoulder at the crossbar.
                translate([0,99,0]) rotate([90,0,0]) linear_extrude(10)
                    offset(r=2) offset(delta=-2) union() {
                        translate([leg,38.5]) square([w,deck_z-38.5]);
                        hull() {
                            translate([leg,63]) square([w,5]);
                            translate([x<0?leg:leg+w-26,deck_z-5]) square([26,5]);
                        }
                    }
            }
        }
        if (screws) {
            // Let the case keys rise to their seats before the shaft takes load.
            lock_pocket(slide_lock_x,57.5,1);
            hull() for(z=[56.5,57.5]) translate([slide_lock_x,101,z]) rotate([90,0,0]) cylinder(d=3.6,h=15);
            // Tap the shoe only. The full screw tip enters the deck socket.
            lock_pocket(0,deck_z+4);
            translate([0,lock_seat,deck_z+4]) rotate([-90,0,0]) blind_pilot(0,10);
        }
    }
}

// The foot is printed with the spacer on its broad face. The channel
// is open on top of the flat-printed carrier. Both slopes are 45 degrees.
module spacer_key() {
    w = riser_half;
    n = w-3;
    yz_profile(-51,102,[[-w,-5],[w,-5],[w,-3],[n,0],[n,0.6],
                       [-n,0.6],[-n,0],[-w,-3]]);
}
foot_channel_depth = 5.5;
module foot_channel() {
    yz_profile(-51,145,[[-6.4,-foot_channel_depth],[6.4,-foot_channel_depth],[6.4,-2.8],
                        [3.6,0],[3.6,1],[-3.6,1],[-3.6,0],[-6.4,-2.8]]);
}
// With a 12 mm deck and a 6 mm foot the M3 x 16 tip stops at Z=2.
// Retain 0.5 mm tip clearance and the same socket on the trial piece.
module foot_socket() {
    floor = asa_webs ? 1.5 : 1;
    translate([0,0,floor]) cylinder(d=3.8,h=8-floor);
}
module carrier() {
    difference() {
        union() {
            linear_extrude(deck_t) difference() {
                offset(r=12) square([136,152],center=true);
                offset(r=18) square([74,86],center=true);
            }
            // Deepen the two unsupported spans without raising the feet.
            // Taper the ends before the transverse dovetails.
            for(s=[-1,1]) scale([s,1,1]) hull() {
                translate([58.5,0,deck_t-0.2]) linear_extrude(0.2)
                    offset(r=2) square([3,118],center=true);
                translate([58.5,0,deck_t+7.8]) linear_extrude(0.2)
                    offset(r=2) square([3,100],center=true);
            }
        }
        for(s=[-1,1]) scale([1,s,1]) {
            // Leave a full-height abutment at +44 to stop both shoes.
            yz_profile(-90,134,[[88,6.2],[84.7,9.5],[80.8,9.5],[80.8,14],
                               [92,14],[92,6.2]]);
            // 1.4 mm upward travel at the screw, versus 0.5 at the
            // shoulder. The retainer must not catch uplift first.
            hull() for(z=[3,4]) translate([0,89,z]) rotate([90,0,0])
                cylinder(d=3.8,h=10);
        }
        // Only the +X,+Y corner has two open channels crossing it.
        // Remove the isolated tooth without extending the three closed ends.
        block(post_xy.y,90,post_xy.y,90,deck_t-foot_channel_depth,deck_t+1);
        for(turn=[0,90]) rotate([0,0,turn]) for(s=[-1,1])
            translate([0,s*post_xy.y,deck_t]) {
                foot_channel();
                // Reversing the side tilt swaps the low end of the spacer.
                for(x=turn==0 ? [post_xy.x] : [-post_xy.x,post_xy.x])
                    translate([x,0,-deck_t]) foot_socket();
            }
    }
}
module retainer(length,tapped) {
    color("Silver") {
        cylinder(d=5.5,h=3);
        translate([0,0,-tapped]) cylinder(d=2.6,h=tapped);
        translate([0,0,-length]) cylinder(d=3,h=length-tapped);
    }
}
// Screw passes through a smooth clearance hole before reaching a tapped part.
module through_retainer(clearance) {
    cylinder(d=5.5,h=3);
    translate([0,0,-16]) cylinder(d=2.6,h=16-clearance);
    translate([0,0,-clearance]) cylinder(d=3,h=clearance);
}
module cartridge() {
    for(s=[-1,1]) scale([s,s,1]) {
        color("Teal") solar_shoe();
        translate([0,lock_seat,deck_z+4]) rotate([-90,0,0]) retainer(16,8.8);
        translate([slide_lock_x,lock_seat,57.5]) rotate([-90,0,0]) through_retainer(8.5);
    }
    color("DarkSlateGray") translate([0,0,deck_z]) carrier();
}

// Test both halves in the production print orientations. Only the
// receiver has a stand-in wall and a small foot for bed adhesion.
module slide_trial(key) {
    centre = slide_lock_x;
    if (key)
        translate([-centre,-32.8,99]) rotate([-90,0,0]) intersection() {
            solar_shoe();
            block(centre-9,centre+9,80,101,30,63);
        }
    else translate([-centre,-80,-10]) {
        block(centre-10,centre+10,71.5,88.5,10,12);
        block(centre-9,centre+9,74.5,77,10,62);
        intersection() {
            difference() {slide_sockets();slide_cuts();}
            block(centre-10,centre+10,74,90,9,63);
        }
    }
}

// A 32 mm stack in production print orientations. Relocate one foot
// socket along the constant-section channel to fit both locks on the sample.
module joint_sample(which) {
    if(which=="joint-shoe") translate([0,shelf_t-deck_z,99]) rotate([-90,0,0])
        intersection() {
            solar_shoe();
            block(-16,16,74,100,deck_z-shelf_t-1,deck_z+15);
        }
    if(which=="joint-deck") translate([0,-74.5,0]) difference() {
        intersection() {
            carrier();
            block(-16,16,60,89,-1,13);
        }
        translate([9.5,70.5,0]) foot_socket();
    }
    if(which=="joint-foot") translate([-37,height+lid_t+6,riser_half]) rotate([90,0,0])
        intersection() {
            beam();
            block(21,54,-7,7,height+lid_t-6,height+lid_t+6);
        }
}
