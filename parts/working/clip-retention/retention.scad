// The three-dot brace fitted the vertical LoRa whip. Keep the tested post hooks.
use <../../current/sensor/keyed/antenna_clip.scad>
use <../../current/sensor/keyed/cable_clip.scad>
part="antenna"; // [antenna, cable]
$fn=64;
reach=37; // end wall to vertical LoRa centre, mm
reinforced=true;
linked=true; // join blocks to fork roots without closing the spring slots
dots=3;   // identify trial sizes when off the bed
lora_y=77.55+reach;

module half() {
    // Outside bearing, seated against Y=99. The legs are 10 mm deep.
    polygon([[18.7,106.8],[18.7,100.1],[19.6,99],[25.5,99],
             [26.5,100.2],[26.5,107.5],[24.5,109.5],[17,109.5]]);
    // Post inside corner X=17, Y=89. The lead-in ends in a long flat.
    // Slope the back 0.12 mm toward the post at the outside corner.
    // The little ramp at the root takes up clearance after insertion.
    polygon([[12.1,106.4],[13.45,104.5],[13.45,85.3],[14.15,84.6],
             [16.1,84.6],[19.05,87.6],[19.05,88.96],[17.64,88.84],
             [16.95,89.26],[16.86,104.5],[17.7,105.8],[17.7,107.1]]);
}

// Carry each side of the curve into the crossbar. The extra width fades
// before the mouth so the final part of each arm can still spring open.
module shoulder(x,y) {
    for (side=[-1,1]) translate([x,y]) scale([side,1])
        hull() {
            translate([6.5,107.85-y]) circle(r=2);
            translate([7.85,-4.2]) circle(r=2.1);
            translate([8.15,-1.9]) circle(r=1.65);
            translate([8.35,.2]) circle(r=1.25);
            translate([2,107.85-y]) circle(r=1.9);
        }
}

module mount(braced=false) {
    mirror([1,0,0]) difference() {
        linear_extrude(braced ? 5.6 : 4.6) offset(r=-.32) offset(r=.32) union() {
            translate([-22,105.8]) square([44,3.7]);
            for (s=[-1,1]) scale([s,1]) half();
            children();
        }
        // Keep both hooks at 4.6 in the 5 mm window. On the brace only,
        // build up the crossbar and jaw roots beyond the posts, returning
        // to 4 mm at the tips. The bed face remains completely flat.
        translate([-55,0,0]) rotate([90,0,90]) linear_extrude(110)
            polygon(concat([[82,3.2],[88.2,3.2],[89.6,4.6]],
                braced ? [[102,4.6],[105,5.6],[112.5,5.6],[117.5,4]]
                       : [[104,4.6],[104.6,4]],
                [[135,4],[135,7],[82,7]]));
    }
}

if(part=="antenna") difference() {
    assert(reach>=37 && reach<=40);
    mount(reinforced) {
        if(reinforced) {
            if(linked) {
                root_link();
                jaw_link();
            }
            shoulder(20,lora_y);
            shoulder(-12.25,117.55);
        }
        // Stop the jaw's joining rib short of the gap around the spring.
        intersection() {
            translate([20,lora_y]) cradle(14);
            translate([8,105.8]) square([24,24]);
        }
        translate([-12.25,117.55]) cradle(14);
    }
    // The rigid bar otherwise projects into the shifted seat.
    translate([-20,lora_y,-1]) cylinder(d=14.3,h=7,$fn=128);
    if(reinforced) translate([12.25,117.55,-1]) cylinder(d=14.3,h=7,$fn=128);
    // Shallow identification marks on the last layers, between the arms.
    for (i=[1:1:dots])
        translate([(i-(dots+1)/2)*3,107.65,reinforced ? 5 : 3.4]) cylinder(d=1.8,h=1);
}
if(part=="cable") mount() {
    for (s=[-1,1]) scale([s,1]) hull() {
        translate([-23,105.8]) square([3,3.7]);
        translate([-40.5,107.65]) circle(d=3.7);
    }
    translate([-38,0]) guide(3.2,2,2.5);
    translate([38,0]) guide(5.8,2.25,4.9);
}

// Extend each block into the prong at its root. The round end of the
// remaining slot is at Y104.075, just over 5 mm beyond the post.
module root_link() {
    for (s=[-1,1]) scale([s,1]) difference() {
        translate([16,103.15]) square([4,3.45]);
        translate([17.785,103.15]) circle(r=.925);
    }
}

// Different reaches put the two outer jaw shoulders at different heights.
// Tie each one directly into the corresponding fixed bearing block.
module jaw_link() {
    hull() {
        translate([24.6,103.3]) circle(r=1.9);
        translate([27.85,lora_y-4.2]) circle(r=2.1);
        translate([22.5,106.2]) circle(r=1.5);
    }
    hull() {
        translate([-24.65,106.7]) circle(r=1.85);
        translate([-20.1,113.35]) circle(r=2.1);
        translate([-18,107.8]) circle(r=1.3);
    }
}
