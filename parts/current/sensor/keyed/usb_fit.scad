// ePartners GA8005-1. The stepped ring only fits the earlier CA158 cutout.
fixture = true;
include <../src/sensor_box.scad>
sample = "reducer"; // [reducer,washer,wall,old-wall]

module usb_reducer() {
    // Centre between the D flat and opposite edge to equalise wall thickness.
    offset_x = (legacy_usb_d-legacy_usb_span)/2;
    difference() {
        translate([-offset_x,0,0]) b14_insert(true,legacy=true);
        translate([0,0,-eps]) cylinder(d=usb_d,h=6,$fn=144);
    }
}

module usb_washer() {
    difference() {
        cylinder(d=22,h=1.2,$fn=128);
        translate([0,0,-eps]) cylinder(d=usb_d,h=2,$fn=144);
        translate([0,0,-eps]) cylinder(d1=usb_d+.4,d2=usb_d,h=.2+eps,$fn=144);
    }
}

module usb_wall(legacy=false) {
    // Reproduce the vertical bore with a small foot for printing upright.
    difference() {
        union() {
            block(-13,13,0,service_land,0,27);
            block(-13,13,0,10,0,1.6);
        }
        translate([0,-1,14]) rotate([-90,0,0])
            if (legacy) intersection() {
                cylinder(d=legacy_usb_d,h=6,$fn=144);
                translate([legacy_usb_d/2-legacy_usb_span,-10,-1]) cube([18,20,8]);
            } else cylinder(d=usb_d,h=6,$fn=144);
    }
}

if (sample=="reducer") usb_reducer();
if (sample=="washer") usb_washer();
if (sample=="wall" || sample=="old-wall") usb_wall(sample=="old-wall");
