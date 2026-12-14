// Compact only. X is the direction of travel. The four side sockets
// terminate outside the dry wall and below the removable skirt.
slide_x = [-56,38];
slide_span = 11;
module yz_profile(x,span,points) {
    translate([x,0,0]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(span) polygon(points);
}
module slide_sockets() {
    for(s=[-1,1], x=slide_x) scale([1,s,1]) {
        // Gusset each receiver into the wall at the corner column.
        hull() {
            block(x<0?-48:35,x<0?-41:47,76.1,77,10,60);
            block(x-3.5,x+slide_span,79.5,88.5,25,62);
        }
    }
}
module slide_cuts() {
    for(s=[-1,1]) scale([1,s,1]) {
        for(x=slide_x) yz_profile(x,16,[[80.5,29],[84.4,29],[84.4,38],
            [90,38],[90,54.5],[80.5,45]]);
        // Blind tapped stop above the front socket. No bore into the box.
        translate([43.5,89,57.5]) rotate([-90,0,0]) blind_pilot(0,9);
    }
}

// Local +Y face on the print bed. Use the mirrored print at the other end
// so both stops face the bridge.
deck_z = 90;
deck_t = 12;
deck_rise = deck_z+deck_t-73;
module solar_shoe() {
    difference() {
        union() {
            // Close the 0.5 mm running gap only at the lock screw.
            translate([43.5,88.5,57.5]) rotate([-90,0,0]) cylinder(d=8,h=1);
            // Each 97 mm rail captures one deck edge. The flat underside
            // bears on the shelf before the inclined faces can cam apart.
            yz_profile(-53,97,[[88.4,89],[99,89],[99,104],[81.2,104],
                               [81.2,100],[84.8,100],[88.4,96.4]]);
            // Bridge over the lid and the four screw heads.
            translate([0,0,78]) linear_extrude(12)
                offset(r=3) translate([-53,78.5]) square([100,17.5]);
            for(x=slide_x) {
                w=x<0?9.2:10.6;
                yz_profile(x,w,[[80.9,32.8],[84.1,38.5],[90,38.5],[90,53.8],[80.9,44.7]]);
                // Rounded foot and wide shoulder at the crossbar.
                translate([0,99,0]) rotate([90,0,0]) linear_extrude(10)
                    offset(r=2) offset(delta=-2) union() {
                        translate([x,38.5]) square([w,51.5]);
                        hull() {
                            translate([x,63]) square([w,5]);
                            translate([x<0?x:19,79]) square([x<0?30:29.6,11]);
                        }
                    }
            }
        }
        // Let the case keys rise to their seats before the shaft takes load.
        hull() for(z=[56.5,57.5]) translate([43.5,101,z]) rotate([90,0,0]) cylinder(d=3.6,h=15);
        // Tap the shoe only. The full screw tip enters the deck socket.
        translate([0,99,94]) rotate([-90,0,0]) blind_pilot(0,12);
    }
}

// The foot is printed with the spacer on its broad face. The channel
// is open on top of the flat-printed carrier. Both slopes are 45 degrees.
module spacer_key() {
    yz_profile(-51,102,[[-6,-5],[6,-5],[6,-3],[3,0],[3,0.6],
                       [-3,0.6],[-3,0],[-6,-3]]);
}
module foot_channel() {
    yz_profile(-51,145,[[-6.4,-5.5],[6.4,-5.5],[6.4,-2.8],
                        [3.6,0],[3.6,1],[-3.6,1],[-3.6,0],[-6.4,-2.8]]);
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
        for(turn=[0,90]) rotate([0,0,turn]) for(s=[-1,1])
            translate([0,s*post_xy.y,deck_t]) {
                foot_channel();
                // Reversing the side tilt swaps the low end of the spacer.
                for(x=turn==0 ? [post_xy.x] : [-post_xy.x,post_xy.x])
                    translate([x,0,-11]) cylinder(d=3.8,h=7);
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
module cartridge() {
    for(s=[-1,1]) scale([1,s,1]) {
        color("Teal") solar_shoe();
        translate([0,99,94]) rotate([-90,0,0]) retainer(18,10.8);
        translate([43.5,99,57.5]) rotate([-90,0,0]) retainer(18,10.6);
    }
    color("DarkSlateGray") translate([0,0,deck_z]) carrier();
}

// Test both halves in the production print orientations. Only the
// receiver has a stand-in wall and a small foot for bed adhesion.
module slide_trial(key) {
    if (key)
        translate([-43.3,-32.8,99]) rotate([-90,0,0]) intersection() {
            solar_shoe();
            block(35,50,80,101,30,63);
        }
    else translate([-42,-80,-10]) {
        block(32,52,71.5,88.5,10,12);
        block(33,51,74.5,77,10,62);
        intersection() {
            difference() {slide_sockets();slide_cuts();}
            block(32,52,74,90,9,63);
        }
    }
}

// A 32 mm stack in production print orientations. Relocate one foot
// socket along the constant-section channel to fit both locks on the sample.
module joint_sample(which) {
    if(which=="joint-shoe") translate([0,-78,99]) rotate([-90,0,0])
        intersection() {
            solar_shoe();
            block(-16,16,74,100,77,105);
        }
    if(which=="joint-deck") translate([0,-74.5,0]) difference() {
        intersection() {
            carrier();
            block(-16,16,60,89,-1,13);
        }
        translate([9.5,70.5,1]) cylinder(d=3.8,h=7);
    }
    if(which=="joint-foot") translate([-37,height+lid_t+6,6]) rotate([90,0,0])
        intersection() {
            beam();
            block(21,54,-7,7,height+lid_t-6,height+lid_t+6);
        }
}
