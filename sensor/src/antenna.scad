// Short +Y wall. LoRa sits towards U10 and Wi-Fi towards U8. Measure
// thread reach, connector keying and gasket before fabricating either seat.
lora_x = 20;
wifi_x = -20;

module coax(d,y1,y2,x) {
    translate([x,y1,radio_z]) rotate([-90,0,0]) cylinder(d=d,h=y2-y1);
}

module antenna(x,length) {
    color("Goldenrod") {
        coax(6.2,64,88,x);
        coax(13,71,74,x);
        translate([x,78,radio_z]) rotate([-90,0,0]) rotate([0,0,30])
            cylinder(d=radio_corners,h=3,$fn=6);
    }
    // Horizontal reach places the upright outside the panel overhang.
    color("#303a45") {
        coax(14,81,95,x);
        coax(10,95,118,x);
        translate([x,118,radio_z]) {
            sphere(d=14);
            cylinder(d=14,h=24);
            translate([0,0,24]) cylinder(d1=14,d2=9,h=length-24);
        }
    }
}
