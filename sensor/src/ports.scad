// Trial bulkhead dimensions, mm. Measure the through-panel barrel separately
// from the mating thread. Hex widths include clearance across opposite flats.
m8_bore = 8.4;
m8_corners = 11;              // measured across opposite points
flat_clearance = 0.2;         // per face, before print shrinkage
m8_flat_clearance = 0.30; // extra 0.10 per flat after trial fit
m8_hex = m8_corners*cos(30) + 2*m8_flat_clearance;
radio_bore = 6.5;
radio_corners = 13;           // measured across opposite points
radio_hex = radio_corners*cos(30) + 2*flat_clearance;
m8_x = -20;
pg7_bore = 12.8;   // Jaycar HP0720 trial through-hole. Check the printed gauge first.
pg7_land = 2;
pg7_recess = 25;   // inside clearance for the locknut and tool
solar_xy = [15,57]; // compact floor, +Y towards the antennas
// Mirror the inlet about both axes to keep one seat in each quadrant.
spare_xy = [for (sx=[-1,1], sy=[-1,1]) if (sx<0 || sy<0)
    [sx*solar_xy.x, sy*solar_xy.y]];
port_z = 49.5;  // shared centre height above the print bed
port_shift = 1;
port_land = 2.4;
compact_lip = 1;
port_rim = 16;
assert(port_z + port_rim/2 < height - skirt_depth, "Keep collars below the lid skirt");

// Roof the coupling clearance with 45° side slopes tangent to Ø25.
// Also ramp out from the lip to retain the material under the seal.
// In the port coordinates -Y is up and +Z points out of the wall.
module coupling_relief() {
    r = 12.5;
    translate([0,0,compact_lip]) intersection() {
        linear_extrude(10) hull() {
            circle(r=r);
            translate([0,-r*sqrt(2)]) square(eps,center=true);
        }
        yz_profile(-14,28,[[-r,0],[r+1,0],[r+1,10],[-r-10,10]]);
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
            coupling_relief();
        } else {
            translate([0,0,-2]) cylinder(d1=24,d2=20,h=2);
            // Slope the underside of the lip into the collar. Its front
            // diameter, hex depth and flat seating face stay unchanged.
            d = service ? 14 : port_rim;
            translate([0,0,-eps]) cylinder(d1=d+2*(compact_lip+eps),d2=d,h=compact_lip+eps);
        }
    }
}

module end_port(service,cut) {
    translate([0,port_shift,0]) compact_port(service,cut);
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

module wall_ports(radios, cut=false, spares=false, link=true) {
    if (cut) {
        translate(solar_xy) floor_entry(true);
        for (xy=spare_xy) translate(xy) floor_entry(spares);
    }
    r16_ports(cut,link);
    for (x=radios) translate([x,body.y/2,port_z]) end_port(false,cut);
    // Where the Wi-Fi relief meets the lid driver bore, a thin wedge of
    // the flare starts in mid-air. Trim just that outer quadrant and
    // restore the round bore at 45° below the screw head bearing face.
    if (cut && len(radios)>1)
        translate([0,86,0]) rotate([90,0,0]) linear_extrude(4.5)
            polygon([[-3.35,57],[0,57],[0,60.6],[-1.15,60.6],[-3.35,58.4]]);
}
