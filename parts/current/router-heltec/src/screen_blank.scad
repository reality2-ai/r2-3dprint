// Removable screen blank: reuse the existing lid instead of reprinting it.
// The same reinforced spring-finger profile as the HDMI/SD covers, in PETG.
use <router_heltec_case.scad>
use <dfr1195_adapter.scad>
part="cover"; // [cover, installed, closed, interference, contact, retention-left, retention-right, coverage]
$fn=48;
spec=router_screen_cover_interface();
centre=spec[0];
size=spec[1];
base_height=spec[2];
lid_height=spec[3];
face=spec[4];
preload=spec[5];
hook=spec[6];
lid_top=base_height+lid_height;
assert(abs(lid_height-spec[7])<0.001,"Side-cover profile requires matching lid/wall thickness");

module screen_blank() { service_cover(size,preload,hook); }
module screen_frame(pull=0) {
    translate([centre[0],centre[1],lid_top+face+pull]) rotate([180,0,0]) children();
}
module blank_installed(pull=0) { screen_frame(pull) screen_blank(); }
module lid_surface_frame() {
    translate([centre[0],centre[1],lid_top]) rotate([180,0,0]) children();
}
module existing_lid() { translate([0,0,base_height]) lid(); }
module spring_masks() { lid_surface_frame() spring_contact_zones(size,preload); }
module blank_scene() {
    scene(); // DFR1195, holder and 40 mm cable route; lid is added below.
    color("#e6e8df") existing_lid();
    color("#839eab") blank_installed();
}
if(part=="cover") color("#839eab") screen_blank();
else if(part=="installed") {
    color("#e6e8df") existing_lid();
    color("#839eab") blank_installed();
}
else if(part=="closed") blank_scene();
else if(part=="interference") union() {
    difference() {
        intersection() { blank_installed(); existing_lid(); }
        spring_masks();
    }
    intersection() {
        blank_installed();
        union() { base(); installed_adapter(); radio(); cables(); pi_only(); antenna_fittings(); }
    }
}
else if(part=="contact") intersection() {
    blank_installed(); existing_lid(); spring_masks();
}
else if(part=="retention-left" || part=="retention-right") intersection() {
    blank_installed(0.6); existing_lid();
    lid_surface_frame() intersection() {
        hook_contact_zones(size,preload);
        translate([part=="retention-left"?-size[0]:0,-size[1],-1])
            cube([size[0],2*size[1],lid_height+2]);
    }
}
else if(part=="coverage") difference() {
    // No gap through the old display aperture, across the full cap face.
    translate([centre[0]-size[0]/2,centre[1]-size[1]/2,lid_top+0.2])
        cube([size[0],size[1],face-0.4]);
    blank_installed();
}
