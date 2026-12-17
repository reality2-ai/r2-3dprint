// MarikoNode B16 mechanical fit prototype, millimetres.
// Board centre = XY origin, +Y toward antenna, Z=0 on the flat print bed.
use <../../router-heltec/src/router_heltec_case.scad>

part = is_undef(fixture) ? "mounted" : "fixture"; // [base,base-lora,base-three,base-lora-three,base-four,base-lora-four,p105-frame,p105-rail,track-test,port-test,gland-test,lid,lid-colour,lid-body,lid-tree,gasket,gasket-closed,radar-test,welded-plate,plate,rail-base,bracket,metal-bracket,beam-15,beam,beam-35,shoe,carrier,joint-shoe,joint-deck,joint-foot,receiver-test,key-test,assembly,exploded,mounted,clamped,released,unclamped,pressure-strip,keeper-pin,keeper-lock]
compact = !is_undef(factory_radar) && factory_radar;
r16_case = compact && (is_undef(legacy_service) || !legacy_service);
panel_tilt = 25; // [15,25,35]
solar_turn = 0; // [0:Away,90:Towards antennas,-90:Towards service ports]
show_inlay = true; // Assembly preview only. Print the router insert separately.
body = [108,156];
draft_angle = 0.75;   // preliminary draw angle, confirm with toolmaker
wall = 3;
floor_t = 2.4;
lid_t = 3.2;
corner = 10;
// DFRobot SEN0676 V1.1 page 2. Section trace and fit in README.
seat = compact ? 40.7 : 46.7;
radar_gap = 22.4;    // PCB bearing to flat INSIDE face
lens_web = 2.0;      // inferred from the section
aperture = 18.3;     // estimated shoulder radius
lens_rise = 53.65 - (8.5+18.5+17);
profile_fit = 2.515;
height = compact ? 73-lid_t : 87.9;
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
include <antenna.scad>
include <radar.scad>
include <factory.scad>
assert((compact ? seat>32+2.5 : seat-radar_seat>12) && seat-pilot_depth>floor_t);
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
        if (compact && z==0) {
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

module base(studs=true,wifi=true,spares=false) {
    ports = !studs ? [] : wifi ? [lora_x,wifi_x] : [lora_x];
    difference() {
        union() {
            difference() {
                drawn_wall(body,corner,0);
                // Keep the columns inside the compact shell. Adding them
                // after hollowing would break through the bed bevel.
                difference() {
                    drawn_wall(cavity,corner-wall,floor_t);
                    if (compact) corner_columns();
                }
            }
            if (compact) factory_land(); else radar_socket();
            side_tracks(studs);
            seal_rim();
            if (compact) slide_sockets();
            wall_ports(ports,spares=spares);
            if (!compact) corner_columns();
            if (compact) four(seat_xy) translate([0,0,floor_t-eps])
                cylinder(r1=7,r2=3.7,h=4);
            four(seat_xy) translate([0,0,floor_t-eps])
                cylinder(r1=3.5+draft*(seat-floor_t),r2=3.5,h=seat-floor_t+eps);
        }
        if (compact) factory_bore(); else lens_recess();
        wall_ports(ports,cut=true,spares=spares);
        runnel();
        if (compact) slide_cuts();
        if (compact) skirt_drains();
        else four(post_xy) blind_pilot(height);
        clamps() clamp_cut();
        four(seat_xy) blind_pilot(seat);
    }
}

// Reuse the Heltec router lid's tree profile and recess depth, centred here.
logo_depth = lid_logo_spec()[1];
logo_turn = -90; // Rotate the roots from -Y to the bridge plate at -X.
assert(logo_depth>0 && lid_t-logo_depth>=2.4);

module lid(recess=logo_depth) {
    difference() {
        lid_blank();
        if (!compact) four(post_xy) translate([0,0,-eps]) cylinder(d=3.6,h=lid_t+2*eps);
        clamps() lid_pilot();
        translate([0,0,lid_t-recess]) rotate([0,0,logo_turn])
            linear_extrude(recess+eps) lid_logo_profile();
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

module assembly(lift=0) {
    color("LightSlateGray") base();
    if (r16_case) r16_hardware();
    else if (compact) pg7_preview();
    color("DarkOrange") translate([0,0,height-groove_d]) gasket(lift==0);
    color("Ivory") translate([0,0,height+lift]) lid();
    if (show_inlay) color("#10783e")
        translate([0,0,height+lid_t-logo_depth+lift]) rotate([0,0,logo_turn])
            import("../../router-heltec/stl/router-heltec-logo-inlay.stl",convexity=10);
    if (lift==0) clamps() clamp_screw();
}

if (part=="mounted" || (compact && part=="clamped")) mounted();
else if (compact && part=="bracket") mounting_hardware(clamp=true);
else if (compact && part=="unclamped") mounted(clamp=false);
else if (compact && part=="released") mounted(locked=false,clamp=true);
else if (compact && part=="pressure-strip") pressure_strip(); // Metal only.
else if (compact && part=="keeper-pin") through_pin(); // Metal reference only.
else if (compact && part=="keeper-lock") pin_lock();
else if (part=="bracket") translate([0,0,6]) bridge_bracket();
else if (part=="metal-bracket") translate([0,0,6]) metal_bracket();
else if (part=="welded-plate") translate([0,0,111]) rotate([0,-90,0]) plate(true);
else if (part=="plate") translate([0,0,108]) rotate([0,-90,0]) plate();
else if (part=="beam" || part=="beam-15" || part=="beam-35") translate([0,0,6]) rotate([90,0,0]) beam();
else if (compact && (part=="key-test" || part=="receiver-test")) slide_trial(part=="key-test");
else if (compact && (part=="joint-deck" || part=="joint-shoe" || part=="joint-foot")) joint_sample(part);
else if (compact && part=="p105-frame") translate([0,0,14]) rotate([180,0,0]) p105_frame();
else if (compact && part=="p105-rail") p105_print_rail();
else if (compact && part=="carrier") carrier();
else if (compact && (part=="shoe" || part=="shoe-m8"))
    translate([0,0,99]) rotate([-90,0,0]) solar_shoe();
else if (part=="base") base();
else if (part=="base-lora") base(wifi=false);
else if (part==(compact ? "base-four" : "base-three")) base(spares=true);
else if (part==(compact ? "base-lora-four" : "base-lora-three")) base(wifi=false,spares=true);
else if (part=="rail-base") base(false);
else if (compact && (part=="lid-colour" || part=="lid-body" || part=="lid-tree")) colour_lid(part);
else if (part=="lid") translate([0,0,lid_t]) rotate([180,0,0]) lid();
else if (part=="gasket" || part=="gasket-closed") gasket(part=="gasket-closed");
else if (part=="track-test") translate([60.5,0,0]) bolt_track();
else if (compact && part=="gland-test") gland_test();
else if (part=="port-test") {
    if (r16_case) r16_test(); else if (compact) compact_port_test(true); else port_test();
}
else if (part=="antenna-test" && compact) compact_port_test(false);
else if (part=="radar-test") {
    if (compact) factory_test(); else radar_test();
}
else if (part=="assembly") assembly();
else if (part=="exploded") assembly(40);
else if (part!="fixture") assert(false,str("Unknown part ",part));
