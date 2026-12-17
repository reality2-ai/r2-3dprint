// Short +Y wall. LoRa sits towards U10 and Wi-Fi towards U8. Measure
// thread reach, connector keying and gasket before fabricating either seat.
lora_x = 20;
wifi_x = compact ? -12.25 : -20; // Clear the rear key during the 8.25 mm approach.

module coax(d,y1,y2,x) {
    translate([x,y1,port_z]) rotate([-90,0,0]) cylinder(d=d,h=y2-y1);
}

module antenna(x,length) {
    translate([0,port_shift,0]) color("Goldenrod") {
        coax(6.2,64,88,x);
        coax(13,75-port_land,78-port_land,x);
        translate([x,78,port_z]) rotate([-90,0,0]) rotate([0,0,30])
            cylinder(d=radio_corners,h=3,$fn=6);
    }
    // Horizontal reach places the upright outside the panel overhang.
    translate([0,port_shift,0]) color("#303a45") {
        coax(14,81,95,x);
        coax(10,95,118,x);
        translate([x,118,port_z]) {
            sphere(d=14);
            cylinder(d=14,h=24);
            translate([0,0,24]) cylinder(d1=14,d2=9,h=length-24);
        }
    }
}
