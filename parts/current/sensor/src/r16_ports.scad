// B16E2 trial bulkheads. Local Z points out of the service wall.
// Confirm the two samples before printing a batch.
sensor_x = -18.5;
usb_x = 18.5;
service_z = 18.5;
service_face = 78.5;
service_land = 2.7;
sensor_d = 20.8;
sensor_flat = 9; // +X from centre to the flat
// ePartners GA8005-1. Trial clearance around the measured 11 mm thread.
usb_thread = 11;
usb_d = usb_thread + 0.4;

module r16_service(x) {
    translate([x,-service_face,service_z]) rotate([90,0,0]) children();
}

module r16_ports(cut,link=true) {
    for (x=link ? [sensor_x,usb_x] : [usb_x]) r16_service(x) {
        od = x==usb_x ? 23 : 30;
        if (cut) {
            // Clear the rotating Ø29 nut below the solar slide. Trim at
            // most 1 mm from the foot, well below the sliding key.
            if (x==sensor_x) cylinder(d=30.5,h=12);
            // Back relief leaves a flat sealing land in the drafted end.
            translate([0,0,-6]) cylinder(d=od+2,h=6-service_land);
            if (x==usb_x)
                translate([0,0,-6]) cylinder(d=usb_d,h=8,$fn=144);
            else intersection() {
                translate([0,0,-6]) cylinder(d=sensor_d,h=8);
                // Flat to opposite edge 19.4. Flat on the positive X side.
                translate([-21,-15,-7]) cube([21+sensor_flat,30,10]);
            }
        } else translate([0,0,-2]) cylinder(d1=od+3.6,d2=od,h=2);
    }
}

module r16_hardware(link=true) {
    if (link) color("SlateGray") r16_service(sensor_x) {
        cylinder(d=29,h=4.3,$fn=6);
        cylinder(d=20,h=13);
    }
    color("DimGray") r16_service(usb_x) {
        // 14 mm overall body length. Flange and nut are trial envelopes.
        translate([0,0,-11]) cylinder(d=usb_thread,h=12);
        translate([0,0,1]) cylinder(d=14,h=2);
        translate([0,0,-service_land-3]) cylinder(d=17,h=3,$fn=6);
    }
    pg7_preview();
}

module r16_test() {
    // Same draft, reinforcement and cutouts as the full base.
    translate([0,service_face,0]) intersection() {
        base();
        block(-36,36,-83,-68,0,38);
    }
}
