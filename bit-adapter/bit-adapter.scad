// Push-in hex adapter, dimensions in mm across flats (AF).
// Print on the drive end, with the bit socket facing up.
part = "slim"; // [slim,compact,fit-test]
drive_af = 6.35; // nominal 1/4 inch
bit_af = 4;
drive_length = 18;
socket_depth = 13;
drive_clearance = 0.10; // total AF reduction, before the three friction lands
socket_clearance = 0.20; // total AF increase, before lands
drive_land = 0.09; // radial projection
socket_land = 0.14;
nose_d = 6.3;
reach = 50; // from front face of grip to end of slim nose
$fn = 96;

/* [Hidden] */
eps = .02;
test = part=="fit-test";
long = part=="slim";
male = drive_af-drive_clearance;
female = bit_af+socket_clearance;
shaft = test ? 9 : drive_length;
depth = test ? 6 : socket_depth;
grip_d = 11.6;
flare = 3.6;
shoulder = shaft+flare;
grip_end = shoulder+4;
top = long ? grip_end+reach : shoulder+depth+1;
stop = top-depth;
assert(part=="slim" || part=="compact" || test);
assert(shaft>=9 && depth>=6 && stop>=shoulder && grip_d-male<=2*flare);
assert(nose_d/2-(female+.32)/sqrt(3)>.5);
assert(drive_clearance>=0 && socket_clearance>=0);

module hex(af,h,end_af) {
    rotate([0,0,30]) cylinder(h=h,r1=af/sqrt(3),r2=end_af/sqrt(3),$fn=6);
}

// Shallow rounded friction lands centred on alternate flats. The other
// faces and corners stay full length. Positive direction is outwards.
module lands(af,projection,z0,z1,sign) {
    if (projection>0)
        for (a=[0,120,240]) rotate([0,0,a])
            translate([af/2,0,0]) scale([sign,1,1]) hull()
                for (z=[z0,z1])
                    translate([projection-1.1,0,z])
                        scale([1,1,.85]) sphere(r=1.1,$fn=32);
}

module blank() {
    // Lead-in also lifts the first layer flare clear of the working flats.
    hex(male-.9,.6,male);
    translate([0,0,.6]) hex(male,shaft-.6,male);
    // Tangent-like transition with no square undercut at the shaft root.
    hull() {
        translate([0,0,shaft-eps]) hex(male,eps,male);
        translate([0,0,shaft+.85]) hex(male+.55,eps,male+.55);
        translate([0,0,shoulder]) cylinder(d=grip_d,h=eps);
    }
    if (long) {
        translate([0,0,shoulder]) cylinder(d=grip_d,h=4);
        translate([0,0,grip_end]) cylinder(d1=grip_d,d2=nose_d,h=2.8);
        translate([0,0,grip_end+2.8]) cylinder(d=nose_d,h=reach-2.8);
    } else {
        translate([0,0,shoulder]) cylinder(d=grip_d,h=top-shoulder-.8);
        translate([0,0,top-.8]) cylinder(d1=grip_d,d2=grip_d-1.6,h=.8);
    }
    lands(male,drive_land,2.2,6.8,1);
}

// Cut the pressure lands out of the tool, keeping a clear floor and lead-in.
module socket() {
    difference() {
        union() {
            translate([0,0,stop]) hex(female,depth-.6,female);
            translate([0,0,top-.6]) hex(female,.6+eps,female+.32);
        }
        lands(female,socket_land,top-5,top-1.6,-1);
    }
}

difference() {
    blank();
    socket();
}
