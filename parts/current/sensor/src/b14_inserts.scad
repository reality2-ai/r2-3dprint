// B14 conversion inserts for the R16 service end. Print the outside face
// on the bed. Only the RJ45 blank needs alignment with a flat.
// Select b14-wifi-blank, b14-rj45-blank, b14-usb-blank or b14-usb-m8 in sensor_box.scad.
insert_gap = 0.25;  // normal clearance on the arc and on the D flat
insert_flange = 1.6;
insert_bevel = 0.4;

// Keep the old D outside available for retrofit reducers.
legacy_usb_d = 15.85;
legacy_usb_span = 15.05;
module insert_land(usb, length, legacy=false) {
    r = (usb ? (legacy ? legacy_usb_d : usb_d) : sensor_d)/2 - insert_gap;
    flat = (usb ? legacy_usb_span-legacy_usb_d/2 : sensor_flat) - insert_gap;
    // Chamfer both the round edge and the flat on the entering end.
    if (usb && !legacy) rotate_extrude()
        polygon([[0,-eps],[r,-eps],[r,length-insert_bevel],[r-insert_bevel,length],[0,length]]);
    else scale([usb ? -1 : 1,1,1]) intersection() {
        rotate_extrude() polygon([[0,-eps],[r,-eps],[r,length-insert_bevel],
                                  [r-insert_bevel,length],[0,length]]);
        rotate([90,0,0]) linear_extrude(32,center=true)
            polygon([[-16,-2*eps],[flat,-2*eps],[flat,length-insert_bevel],
                     [flat-insert_bevel-eps,length+eps],[-16,length+eps]]);
    }
}

module insert_m8_cut() {
    // Reuse the compact RAK seat allowance. Bridge the two opposed
    // ledges in successive 0.20 mm layers, then close to the round bore.
    module hex_cut(h) {
        translate([0,0,-eps]) rotate([0,0,30])
            cylinder(d=m8_hex/cos(30),h=h+eps,$fn=6);
    }
    translate([0,0,-eps]) cylinder(d=m8_bore,h=8);
    hex_cut(m8_lip);
    for(i=[0,1]) intersection() {
        hex_cut(m8_lip+0.2*(i+1));
        translate([0,0,1]) cube([i==0 ? 14 : m8_bore,m8_bore,4],center=true);
    }
}

module b14_insert(usb, m8=false, legacy=false) {
    assert(!m8 || usb);
    r = usb ? 11.2 : 14.4;
    // Leave the M8 nut bearing face 0.1 mm proud of the internal relief.
    land = service_land + (m8 ? 0.1 : -0.3);
    $fn=128;
    difference() {
        union() {
            rotate_extrude() polygon([[0,0],[r-insert_bevel,0],[r,insert_bevel],
                                      [r,insert_flange],[0,insert_flange]]);
            translate([0,0,insert_flange]) insert_land(usb,land,legacy);
        }
        // Closed sealant reservoir outside the entire port, with a
        // continuous contact band on both sides of the groove.
        translate([0,0,insert_flange-0.4]) difference() {
            cylinder(r=r-0.9,h=0.4+eps);
            translate([0,0,-eps]) cylinder(r=r-2.5,h=0.4+3*eps);
        }
        if(m8) insert_m8_cut();
    }
}

module b14_preview(m8) {
    color("Teal") r16_test();
    for(usb=[false,true]) color(usb ? "Goldenrod" : "LightGrey")
        translate([usb ? usb_x : sensor_x,-insert_flange,service_z])
            rotate([-90,0,0]) b14_insert(usb,usb && m8);
}

// Smooth antenna seat. Seal on the underside of the round flange.
module b14_wifi_blank() {
    $fn = 96;
    radius = port_rim/2 - 0.2;
    stem = radio_bore/2 - insert_gap;
    shoulder = insert_flange;
    tip = shoulder + port_land - 0.4;
    assert(stem + 0.6 < 3.8 && radius > 5 + 0.5);
    difference() {
        union() {
            rotate_extrude() polygon([[0,0],[radius-insert_bevel,0],[radius,insert_bevel],
                                      [radius,insert_flange],[0,insert_flange]]);
            rotate_extrude() polygon([[0,shoulder-eps],[stem,shoulder-eps],
                [stem,tip-insert_bevel],[stem-insert_bevel,tip],[0,tip]]);
        }
        translate([0,0,shoulder-0.4]) difference() {
            cylinder(r=5,h=0.4+eps);
            translate([0,0,-eps]) cylinder(r=3.8,h=0.4+3*eps);
        }
    }
}
