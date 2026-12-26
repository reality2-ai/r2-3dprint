// Actual sensor-clip pocket, cropped to a quick print at the full case's layer phase.
use <../../current/router-heltec/src/router_heltec_case.scad>
part="base-coupon";
if(part=="base-coupon") translate([0,0,-14]) difference() {
    union() {
        translate([-7.8,-10,14]) cube([11.2,20,1.2]);
        translate([-2.4,-10,14]) cube([2.4,20,18]);
        lid_catch_pad();
    }
    lid_catch_pocket();
}
else if(part=="lid-coupon") translate([-8,-10,0]) cube([8,20,2.8]);
