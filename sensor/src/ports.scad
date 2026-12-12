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
// WISKA EMT 16 LG (10062559). The TPE membrane is a bought part.
entry_bore = 16.6;
entry_z = 59;
solar_y = 26.25; // opposite J1 on both B14 and B16
pad_y = [-47,-17];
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
            // Roll the lower edges into the wall, keeping both seating
            // faces flat. Local +Y is down in the assembled case.
            translate([0,0,-4]) cylinder(d=20,h=4);
            hull() {
                translate([0,0,-4]) cylinder(d=20,h=eps);
                translate([0,1.3,-2.8]) cylinder(d=20,h=eps);
            }
            hull() {
                translate([0,0,-eps]) cylinder(d=port_rim,h=eps);
                translate([0,0,depth-eps]) cylinder(d=port_rim,h=eps);
                translate([0,depth+.7,-.6]) cylinder(d=port_rim,h=eps);
            }
        }
    }
}

// Flatten the drafted wall around the membrane. Relieve the inside
// for the snap lip and leave the specified 2 mm clamping thickness.
module membrane_seat(cut=false, open=true) {
    rotate([-90,0,0]) {
        if (cut) {
            if (open) translate([0,0,-6]) cylinder(d=entry_bore,h=7);
            else translate([0,0,-.35]) cylinder(d1=0,d2=.7+2*eps,h=.35+eps);
            // Incline the roof of the inner recess, leaving the full
            // Ø25 snap clearance and the 2 mm flat seat at the wall.
            hull() {
                translate([0,0,-2-eps]) cylinder(d=25,h=eps);
                translate([0,0,-6]) cylinder(d=25,h=eps);
                translate([0,-2.4,-4.2]) cylinder(d=25,h=eps);
            }
        } else hull() {
            translate([0,0,-2.5]) cylinder(d=24,h=2.5);
            translate([0,1.2,-2.5]) cylinder(d=24,h=1.5);
        }
    }
}

// The +X wall faces away from the bridge. Leave the spare seats
// undrilled by default, with a shallow centre mark outside.
module wall_ports(radios, cut=false, spares=false) {
    for (y=concat([solar_y],pad_y))
        translate([body.x/2,y,entry_z]) rotate([0,0,-90])
            membrane_seat(cut, y==solar_y || spares);
    translate([m8_x,-body.y/2,port_z]) rotate([0,0,180]) port(true,cut);
    for (x=radios) translate([x,body.y/2,port_z]) port(false,cut);
}

// Print upright on the foot to reproduce the horizontal holes in the shell.
// One shared RP-SMA gauge covers both antennas.
module port_test() {
    difference() {
        union() {
            block(-41,41,-4,0,0,28);
            block(-41,41,-8,4,0,2.4);
            for (x=[-26,0]) translate([x,0,15]) port(x<0);
            translate([26,0,15]) membrane_seat();
        }
        for (x=[-26,0]) translate([x,0,15]) port(x<0,true);
        translate([26,0,15]) membrane_seat(true);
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
