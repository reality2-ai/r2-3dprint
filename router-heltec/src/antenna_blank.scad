// Wi-Fi antenna blank for the Heltec case, including slightly oval prints.
// Print the broad outer face flat, four flexible PETG fingers pointing upward.
use <router_heltec_case.scad>
part="plug"; // [plug, installed, interference, retention, oval-x, oval-y, coverage]
$fn=64;
spec=router_antenna_blank_interface();
panel=spec[4];
hole=spec[3];
cap_d=12;
face=1.6;
stem_d=6;
bore_d=4;
hook_d=6.8;
tip_d=4.8;
slot=1.2;
eps=0.02;
module cap() {
    rotate_extrude() polygon([[0,0],[(cap_d-0.8)/2,0],
        [cap_d/2,0.4],[cap_d/2,face],[0,face]]);
}
module fingers() {
    difference() {
        // One continuous outline avoids flat ledges at overlapping cones.
        rotate_extrude() polygon([[0,face-eps],[stem_d/2,face-eps],
            [stem_d/2,face+panel],[hook_d/2,face+panel+0.5],
            [tip_d/2,face+panel+2],[0,face+panel+2]]);
        translate([0,0,face-eps]) cylinder(d=bore_d,h=panel+3);
        for(a=[0,90]) rotate([0,0,a])
            translate([-slot/2,-cap_d/2,face-eps]) cube([slot,cap_d,panel+3]);
    }
}
module plug() { cap(); fingers(); }
module panel_coupon(axes=[hole,hole]) {
    difference() {
        // Ignore the intentional zero-thickness flange seating contact.
        translate([-7,-7,face+eps]) cube([14,14,panel-eps]);
        translate([0,0,face-eps]) scale([axes[0],axes[1],1]) cylinder(d=1,h=panel+2*eps,$fn=128);
    }
}
module compressed_fingers(shift=0.15) {
    // Rigid quadrant-position proxy only, not a spring-force/strain simulation.
    for(x=[-1,1],y=[-1,1]) translate([-x*shift,-y*shift,0]) intersection() {
        fingers();
        translate([x<0?-8:0,y<0?-8:0,face]) cube([8,8,panel+3]);
    }
}
module installed_plug() {
    translate([spec[0],spec[1]+face,spec[2]]) rotate([90,0,0]) plug();
}
if(part=="plug") color("#839eab") plug();
else if(part=="installed") {
    color("#d8ddd9") base();
    color("#e6e8df") translate([0,0,32]) lid(window=false);
    color("#839eab") installed_plug();
}
else if(part=="interference") intersection() { plug(); panel_coupon(); }
else if(part=="retention") intersection() {
    translate([0,0,-0.8]) fingers(); panel_coupon();
}
else if(part=="oval-x" || part=="oval-y") intersection() {
    compressed_fingers(); panel_coupon(part=="oval-x"?[7,5.8]:[5.8,7]);
}
else if(part=="coverage") difference() {
    // A 7 x 5.8 oval is hidden by the solid face, with ample outer overlap.
    translate([0,0,0.7]) scale([7,5.8,1]) cylinder(d=1,h=0.2,$fn=128);
    cap();
}
