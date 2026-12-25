// Trial adapter for the existing D-shaped CA158 opening. Dimensions in mm.
// The published 14 mm dimension is the socket length. Check the actual thread.
fixture = true;
include <../../current/sensor/src/sensor_box.scad>

bore = 11.4;
backer = false;
washer_t = 1.2;
// Centre the bore between the flat and the far edge. This gives the
// largest trial a 1.075 mm minimum wall before the insertion bevel.
offset_x = (legacy_usb_d-legacy_usb_span)/2;
assert(bore >= 9 && bore <= 12.4, "Check the remaining D wall for other sizes");
difference() {
    if (backer)
        cylinder(d=22,h=washer_t,$fn=128);
    else
        // Existing external sealant groove and D key. Finish the key
        // 0.3 below the wall so the backing washer bears on the case.
        translate([-offset_x,0,0]) b14_insert(true,legacy=true);
    translate([0,0,-eps]) cylinder(d=bore,h=6,$fn=128);
    // Small lead-in against first-layer spread, on the washer only.
    if (backer) translate([0,0,-eps])
        cylinder(d1=bore+.4,d2=bore,h=.2+eps,$fn=128);
}
