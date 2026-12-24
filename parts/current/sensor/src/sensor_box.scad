// MarikoNode 73 mm B14 / B16 mechanical fit prototype, millimetres.
// Board centre = XY origin, +Y toward antenna, Z=0 on the flat print bed.
use <../../router-heltec/src/router_heltec_case.scad>

part = is_undef(fixture) ? "mounted" : "fixture"; // [b14-wifi-blank,b14-rj45-blank,b14-usb-blank,b14-usb-m8,b14-blanks,b14-m8,base,base-b14,base-four,p105-frame,p105-rail,track-test,port-test,antenna-test,gland-test,lid,lid-outline,lid-colour,lid-body,lid-tree,gasket,gasket-closed,radar-test,welded-plate,plate,bracket,beam-15,beam,beam-45,shoe,carrier,joint-shoe,joint-deck,joint-foot,receiver-test,key-test,assembly,exploded,mounted,mounted-b14,clamped,released,unclamped,pressure-strip,keeper-pin,keeper-lock]
panel_tilt = 25; // [15,25,45]
solar_turn = 0; // [0:Away,90:Towards antennas,-90:Towards service ports]
show_inlay = true; // Assembly preview only. Print the router insert separately.
body = [108,156];
draft_angle = 0.75;   // preliminary draw angle, confirm with toolmaker
wall = 3;
floor_t = 2.4;
lid_t = 3.2;
corner = 10;
// DFRobot SEN0676 V1.1 page 2. Section trace and fit in compact.md.
seat = 40.7;
height = 73-lid_t;
board_t = 1.6;
pilot = 2.65;           // trial M3 tap drill in printed material
pilot_depth = 10;
eps = 0.02;
$fn = 64;

cavity = body - [2*wall,2*wall];
post_xy = body/2 - [7.5,7.5];
seat_xy = [37.5,48.5];
pcb_top = seat + board_t;
draft = tan(draft_angle);
include <mount.scad>
include <seal.scad>
include <r16_ports.scad>
include <ports.scad>
include <b14_inserts.scad>
include <antenna.scad>
include <factory.scad>
assert(seat>32+2.5 && seat-pilot_depth>floor_t);
assert(height-pcb_top >= 21.7+0.8+3, "Leave room over the taped pack");

module four(xy) {
    for (sx=[-1,1],sy=[-1,1]) translate([sx*xy.x,sy*xy.y,0]) children();
}

module rounded(size,r,h) {
    linear_extrude(h) offset(r=r) square(size-[2*r,2*r],center=true);
}

// Draw opens toward the lid. At the rim both profiles retain their original
// size so the lid ribs and the existing PCB pattern stay in place.
module drawn_wall(size,r,z) {
    inset = (height-z)*draft;
    hull() {
        if (z==0) {
            // Bed relief on the outside only. Keep the entire flat floor inside.
            bevel = 1.2;
            start = inset+bevel;
            end = (height-bevel)*draft;
            rounded(size-[2*start,2*start],r-start,eps);
            translate([0,0,bevel]) rounded(size-[2*end,2*end],r-end,eps);
        } else translate([0,0,z]) rounded(size-[2*inset,2*inset],r-inset,eps);
        translate([0,0,height-eps]) rounded(size,r,eps);
    }
}

module blind_pilot(top,depth=pilot_depth) {
    translate([0,0,top-depth]) cylinder(d=pilot,h=depth+eps);
    translate([0,0,top-0.5]) cylinder(d1=pilot,d2=pilot+1.04,h=0.5+eps);
}

module corner_columns() {
    four(post_xy) cylinder(r1=4.8+height*draft,r2=4.8,h=height);
}

module base(wifi=true,spares=false,link=true,columns=true) {
    ports = wifi ? [lora_x,wifi_x] : [lora_x];
    difference() {
        union() {
            difference() {
                drawn_wall(body,corner,0);
                // Keep the columns inside the compact shell. Adding them
                // after hollowing would break through the bed bevel.
                difference() {
                    drawn_wall(cavity,corner-wall,floor_t);
                    if(columns) corner_columns();
                }
            }
            factory_land();
            side_tracks();
            // The drafted bed bevel starts 0.114 mm inboard of the track
            // backs. Continue the floor under both roots to the keeper eyes.
            for (s=[-1,1]) scale([1,s,1])
                block(-52.2,-51.6,(rail_pitch-track_width)/2-6,
                      (rail_pitch+track_width)/2,0,1.2);
            seal_rim(inner_drop=columns ? 0 : .6);
            slide_sockets();
            wall_ports(ports,spares=spares,link=link);
            four(seat_xy) translate([0,0,floor_t-eps])
                cylinder(r1=7,r2=3.7,h=4);
            four(seat_xy) translate([0,0,floor_t-eps])
                cylinder(r1=3.5+draft*(seat-floor_t),r2=3.5,h=seat-floor_t+eps);
        }
        factory_bore();
        wall_ports(ports,cut=true,spares=spares,link=link);
        runnel();
        slide_cuts();
        skirt_drains();
        clamps() clamp_cut();
        four(seat_xy) blind_pilot(seat);
    }
}

// Share the Heltec tree artwork, but keep 2.4 mm behind the sensor lid recess.
logo_depth = 0.8;
logo_turn = -90; // Rotate the roots from -Y to the bridge plate at -X.
assert(logo_depth>0 && lid_t-logo_depth>=2.4);

// A single-spool lid keeps the face flush on both sides of the groove.
// Centre the 0.8 mm stroke on the original contours, including the roots.
module lid_mark(outlined) {
    if (outlined) difference() {
        offset(r=0.4) lid_logo_profile();
        offset(r=-0.4) lid_logo_profile();
    }
    else lid_logo_profile();
}

module lid(recess=logo_depth, outlined=false) {
    difference() {
        lid_blank();
        clamps() lid_pilot();
        translate([0,0,lid_t-recess]) rotate([0,0,logo_turn])
            linear_extrude(recess+eps) lid_mark(outlined);
    }
}

// Flush, face-down two-colour alternative. Both exports share the bed
// datum and the exact tree contour, without the separate insert's grips.
module colour_lid(piece, depth=0.2) {
    assert(depth>0 && depth<=logo_depth);
    translate([0,0,lid_t]) rotate([180,0,0]) {
        if (piece!="lid-tree") color("White") lid(depth);
        if (piece!="lid-body") color("#107853")
            translate([0,0,lid_t-depth]) rotate([0,0,logo_turn])
                linear_extrude(depth) lid_logo_profile();
    }
}

module assembly(lift=0,b14=false) {
    color("LightSlateGray") base(wifi=!b14,link=!b14);
    r16_hardware(link=!b14);
    color("DarkOrange") translate([0,0,height-groove_d]) gasket(lift==0);
    color("Ivory") translate([0,0,height+lift]) lid();
    if (show_inlay) color("#10783e")
        translate([0,0,height+lid_t-logo_depth+lift]) rotate([0,0,logo_turn])
            import("../../router-heltec/stl/router-heltec-logo-inlay.stl",convexity=10);
    if (lift==0) clamps() clamp_screw();
}

if (part=="mounted" || part=="clamped") mounted();
else if (part=="mounted-b14") mounted(b14=true);
else if (part=="b14-wifi-blank") b14_wifi_blank();
else if (part=="b14-rj45-blank") b14_insert(false);
else if (part=="b14-usb-blank") b14_insert(true);
else if (part=="b14-usb-m8") b14_insert(true,true);
else if (part=="b14-blanks" || part=="b14-m8") b14_preview(part=="b14-m8");
else if (part=="bracket") mounting_hardware(clamp=true);
else if (part=="unclamped") mounted(clamp=false);
else if (part=="released") mounted(locked=false,clamp=true);
else if (part=="pressure-strip") pressure_strip(); // Metal only.
else if (part=="keeper-pin") through_pin(); // Metal reference only.
else if (part=="keeper-lock") pin_lock();
else if (part=="welded-plate") translate([0,0,111]) rotate([0,-90,0]) plate(true);
else if (part=="plate") translate([0,0,108]) rotate([0,-90,0]) plate();
else if (part=="beam" || part=="beam-15" || part=="beam-45") translate([0,0,riser_half]) rotate([90,0,0]) beam();
else if (part=="key-test" || part=="receiver-test") slide_trial(part=="key-test");
else if (part=="joint-deck" || part=="joint-shoe" || part=="joint-foot") joint_sample(part);
else if (part=="p105-frame") translate([0,0,14]) rotate([180,0,0]) p105_frame();
else if (part=="p105-rail") p105_print_rail();
else if (part=="carrier") carrier();
else if (part=="shoe")
    translate([0,0,99]) rotate([-90,0,0]) solar_shoe();
else if (part=="base") base();
else if (part=="base-b14") base(wifi=false,link=false);
else if (part=="base-four") base(spares=true);
else if (part=="lid-colour" || part=="lid-body" || part=="lid-tree") colour_lid(part);
else if (part=="lid" || part=="lid-outline")
    translate([0,0,lid_t]) rotate([180,0,0])
        lid(part=="lid-outline" ? 0.4 : logo_depth, outlined=part=="lid-outline");
else if (part=="gasket" || part=="gasket-closed") gasket(part=="gasket-closed");
else if (part=="track-test") translate([60.5,0,0]) bolt_track();
else if (part=="gland-test") gland_test();
else if (part=="port-test") {
    r16_test();
}
else if (part=="antenna-test") compact_port_test(false);
else if (part=="radar-test") {
    factory_test();
}
else if (part=="assembly") assembly();
else if (part=="exploded") assembly(40);
else if (part!="fixture") assert(false,str("Unknown part ",part));
