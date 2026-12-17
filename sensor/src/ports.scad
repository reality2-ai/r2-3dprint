// Trial bulkhead dimensions, mm. Measure the through-panel barrel separately
// from the mating thread. Hex widths include clearance across opposite flats.
m8_bore = 8.4;
m8_corners = 11;              // measured across opposite points
flat_clearance = 0.2;         // per face, before print shrinkage
m8_flat_clearance = compact ? 0.30 : flat_clearance; // extra 0.10 per flat after trial fit
m8_hex = m8_corners*cos(30) + 2*m8_flat_clearance;
m8_depth = 1.6;
radio_bore = 6.5;
radio_corners = 13;           // measured across opposite points
radio_hex = radio_corners*cos(30) + 2*flat_clearance;
radio_depth = 1.6;
m8_x = -20;
entry_bore = 16.6; // WISKA side entries on the tall case only
pg7_bore = 12.8;   // Jaycar HP0720 trial through-hole. Check the printed gauge first.
pg7_land = 2;
pg7_recess = 25;   // inside clearance for the locknut and tool
entry_z = 59; // side entries on the taller bare-board case
solar_y = 26.25; // opposite J1 on both B14 and B16
pad_y = [-47,-17];
solar_xy = [15,57]; // compact floor, +Y towards the antennas
// Mirror the inlet about both axes to keep one seat in each quadrant.
spare_xy = [for (sx=[-1,1], sy=[-1,1]) if (sx<0 || sy<0)
    [sx*solar_xy.x, sy*solar_xy.y]];
port_z = compact ? 49.5 : 61.5;  // shared centre height above the print bed
port_shift = compact ? 1 : 0;
port_land = compact ? 2.4 : 4;
compact_lip = 1;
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

// Clear the plug locally under the flare instead of standing the whole
// connector out on a cone. Local cylinder axis points outwards.
module compact_port(service,cut) {
    bore = service ? m8_bore : radio_bore;
    af = service ? m8_hex : radio_hex;
    rotate([-90,0,0]) {
        if (cut) {
            translate([0,0,-6]) cylinder(d1=19+2*(6-port_land),d2=19,h=6-port_land);
            translate([0,0,-6]) cylinder(d=bore,h=8);
            rotate([0,0,30]) cylinder(d=af/cos(30),h=compact_lip+eps,$fn=6);
            // Keep a Ø24 coupling clear down to the shallow hex lip.
            translate([0,0,compact_lip]) cylinder(d=25,h=10);
        } else {
            translate([0,0,-2]) cylinder(d1=24,d2=20,h=2);
            translate([0,0,-eps]) cylinder(d=service ? 14 : port_rim,h=compact_lip+eps);
        }
    }
}

module end_port(service,cut) {
    if (compact) translate([0,port_shift,0]) compact_port(service,cut);
    else port(service,cut);
}

// Take either end wall directly from the case, with the outside facing -Y.
// Start the section inside the foot to avoid coincident bottom faces.
module compact_port_test(service) {
    translate([-m8_x,78,36-height]) intersection() {
        rotate([0,0,service ? 0 : 180]) base(wifi=false);
        block(m8_x-16,m8_x+16,-90,-67,height-35,height+1);
    }
    block(-16,16,-8,8,0,2);
}

// Flat washer face on the bed. Keep the grip short for the PG7 locknut.
// The spare pads have only a shallow drill centre on the outside.
module floor_entry(open,bore=pg7_bore) {
    translate([0,0,pg7_land]) cylinder(d=pg7_recess,h=floor_t-pg7_land+eps);
    translate([0,0,-eps])
        if (open) cylinder(d=bore,h=floor_t+2*eps,$fn=96);
        else cylinder(d1=.7+2*eps,d2=0,h=.35+eps);
}

// Purchased hardware shown only in compact assembly views. Trial PG7 sizes.
module pg7_preview() {
    translate(solar_xy) {
        color("#343e49") difference() {
            union() {
                translate([0,0,-1]) cylinder(d=12.5,h=7);
                translate([0,0,-6]) cylinder(d=16/cos(30),h=5,$fn=6);
                translate([0,0,-11]) cylinder(d=14,h=6);
            }
            translate([0,0,-12]) cylinder(d=5,h=19);
        }
        color("#dd963c") translate([0,0,-1]) difference() {
            cylinder(d=18,h=1);
            translate([0,0,-eps]) cylinder(d=12.6,h=1+2*eps);
        }
        color("#536270") translate([0,0,pg7_land]) difference() {
            cylinder(d=16/cos(30),h=3.5,$fn=6);
            translate([0,0,-eps]) cylinder(d=12.6,h=3.5+2*eps);
        }
        color("#242d36") difference() {
            union() {
                translate([0,0,-23]) cylinder(d1=11,d2=17.2,h=3);
                translate([0,0,-20]) cylinder(d=17.2,h=10);
                for (a=[0:15:345]) rotate(a) translate([8.5,0,-19.4]) cylinder(d=1.1,h=8.8,$fn=12);
            }
            translate([0,0,-24]) cylinder(d=4.4,h=15);
            translate([0,0,-12]) cylinder(d=14.2,h=3);
        }
        color("#d77c39") translate([0,0,-35]) cylinder(d=4,h=52);
    }
}

// Same pitch, recess and print orientation as the floor. Labels face inside.
module gland_test() {
    difference() {
        linear_extrude(floor_t) offset(r=3) square([84,34],center=true);
        for(i=[-1:1]) translate([30*i,0,0]) {
            d=pg7_bore+.4*i;
            translate([0,3,0]) floor_entry(true,d);
            translate([0,-15,floor_t-.4]) linear_extrude(.4+eps)
                text(str(d),size=4,halign="center",valign="center",font="Liberation Sans:style=Bold");
        }
    }
}

module wall_ports(radios, cut=false, spares=false) {
    if (compact) {
        if (cut) {
            translate(solar_xy) floor_entry(true);
            for (xy=spare_xy) translate(xy) floor_entry(spares);
        }
    } else for (y=concat([solar_y],pad_y))
        translate([body.x/2,y,entry_z]) rotate([0,0,-90])
            membrane_seat(cut, y==solar_y || spares);
    if (r16_case) r16_ports(cut);
    else translate([m8_x,-body.y/2,port_z]) rotate([0,0,180]) end_port(true,cut);
    for (x=radios) translate([x,body.y/2,port_z]) end_port(false,cut);
    // Where the Wi-Fi relief meets the lid driver bore, a thin wedge of
    // the flare starts in mid-air. Trim just that outer quadrant and
    // restore the round bore at 45° below the screw head bearing face.
    if (compact && cut && len(radios)>1)
        translate([0,86,0]) rotate([90,0,0]) linear_extrude(4.5)
            polygon([[-3.35,57],[0,57],[0,60.6],[-1.15,60.6],[-3.35,58.4]]);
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
    color("Silver") translate([m8_x,-78-port_shift,port_z]) rotate([90,0,0]) {
        translate([0,0,-14]) cylinder(d=8,h=23);
        translate([0,0,-port_land-4]) cylinder(d=16,h=4);
        rotate([0,0,30]) cylinder(d=m8_corners,h=3,$fn=6);
    }
}
