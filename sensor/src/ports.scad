// Trial bulkhead dimensions, mm. Measure the through-panel barrel separately
// from the mating thread. Hex widths include clearance across opposite flats.
m8_bore = 8.4;
m8_corners = 11;              // measured across opposite points
flat_clearance = 0.2;         // per face, before print shrinkage
m8_hex = m8_corners*cos(30) + 2*flat_clearance;
m8_depth = 1.6;
radio_bore = 6.5;
radio_corners = 13;           // measured across opposite points
radio_hex = radio_corners*cos(30) + 2*flat_clearance;
radio_depth = 1.6;
m8_x = -20;
port_z = 61.5;  // shared centre height above the print bed
port_rim = 16;
assert(port_z + port_rim/2 < height - skirt_depth, "Keep collars below the lid skirt");

// Local +Y faces outside. The flat faces at Y = -4 and 0 keep the original
// clamping thickness. Only the anti-rotation rim extends past the seat.
module port(service, cut=false) {
    bore = service ? m8_bore : radio_bore;
    af = service ? m8_hex : radio_hex;
    depth = service ? m8_depth : radio_depth;
    assert(af > bore && port_rim > af/cos(30)+2 && depth > 0);
    rotate([-90,0,0]) {
        if (cut) {
            translate([0,0,-5]) cylinder(d=bore,h=6+depth);
            // Point up, so the upper two flats slope towards the crown.
            rotate([0,0,30]) cylinder(d=af/cos(30),h=depth+eps,$fn=6);
        } else {
            translate([0,0,-4]) cylinder(d=20,h=4);
            translate([0,0,-eps]) cylinder(d=port_rim,h=depth+eps);
        }
    }
}

module end_ports(radios, cut=false) {
    translate([m8_x,-body.y/2,port_z]) rotate([0,0,180]) port(true,cut);
    for (x=radios) translate([x,body.y/2,port_z]) port(false,cut);
}

// Print upright on the foot to reproduce the horizontal holes in the shell.
// One shared RP-SMA gauge covers both antennas.
module port_test() {
    difference() {
        union() {
            block(-28,28,-4,0,0,28);
            block(-28,28,-8,4,0,2.4);
            for (x=[-13,13]) translate([x,0,15]) port(x<0);
        }
        for (x=[-13,13]) translate([x,0,15]) port(x<0,true);
    }
}

// Service hardware envelope: inner washer/nut, barrel, captured hex and
// exposed mating thread. No wires or contacts modelled.
module m8_fitting() {
    color("Silver") translate([m8_x,-78,port_z]) rotate([90,0,0]) {
        translate([0,0,-14]) cylinder(d=8,h=23);
        translate([0,0,-8]) cylinder(d=16,h=4);
        rotate([0,0,30]) cylinder(d=m8_corners,h=3,$fn=6);
    }
}
