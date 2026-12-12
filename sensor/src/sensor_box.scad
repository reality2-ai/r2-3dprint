// MarikoNode B16 mechanical fit prototype, millimetres.
// Board centre = XY origin, +Y toward antenna, Z=0 on the flat print bed.
use <../../router-heltec/src/router_heltec_case.scad>

part = is_undef(fixture) ? "mounted" : "fixture"; // [base,base-lora,base-three,base-lora-three,track-test,port-test,lid,gasket,gasket-closed,radar-test,welded-plate,plate,rail-base,bracket,metal-bracket,beam-15,beam,beam-35,assembly,exploded,mounted]
show_inlay = true; // Assembly preview only. Print the router insert separately.
body = [108,156];
draft_angle = 0.75;   // preliminary draw angle, confirm with toolmaker
wall = 3;
floor_t = 2.4;
lid_t = 3.2;
corner = 10;
// DFRobot SEN0676 V1.1 page 2. Section trace and fit in README.
seat = 46.7;         // retain the main PCB datum independently of the radar
radar_gap = 22.4;    // PCB bearing to flat INSIDE face
lens_web = 2.0;      // inferred from the section
aperture = 18.3;     // estimated shoulder radius
lens_rise = 53.65 - (8.5+18.5+17);
profile_fit = 2.515;
height = seat + 41.2; // clear the connector envelopes below the sloping rim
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
include <ports.scad>
include <antenna.scad>
include <radar.scad>
assert(seat-radar_seat>12 && seat-pilot_depth>floor_t);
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
        translate([0,0,z]) rounded(size-[2*inset,2*inset],r-inset,eps);
        translate([0,0,height-eps]) rounded(size,r,eps);
    }
}

module blind_pilot(top,depth=pilot_depth) {
    translate([0,0,top-depth]) cylinder(d=pilot,h=depth+eps);
    translate([0,0,top-0.5]) cylinder(d1=pilot,d2=pilot+1.04,h=0.5+eps);
}

module base(studs=true,wifi=true,spares=false) {
    ports = !studs ? [] : wifi ? [lora_x,wifi_x] : [lora_x];
    difference() {
        union() {
            difference() {
                drawn_wall(body,corner,0);
                drawn_wall(cavity,corner-wall,floor_t);
            }
            radar_socket();
            side_tracks(studs);
            seal_rim();
            wall_ports(ports,spares=spares);
            // The corner columns overlap both walls. No pillars at the waist.
            four(post_xy) cylinder(r1=4.8+height*draft,r2=4.8,h=height);
            four(seat_xy) translate([0,0,floor_t-eps])
                cylinder(r1=3.5+draft*(seat-floor_t),r2=3.5,h=seat-floor_t+eps);
        }
        lens_recess();
        wall_ports(ports,cut=true,spares=spares);
        runnel();
        four(post_xy) blind_pilot(height);
        clamps() clamp_cut();
        four(seat_xy) blind_pilot(seat);
    }
}

// Reuse the Heltec router lid's tree profile and recess depth, centred here.
logo_depth = lid_logo_spec()[1];
assert(logo_depth>0 && lid_t-logo_depth>=2.4);

module lid() {
    difference() {
        lid_blank();
        four(post_xy) translate([0,0,-eps]) cylinder(d=3.6,h=lid_t+2*eps);
        clamps() lid_pilot();
        translate([0,0,lid_t-logo_depth]) linear_extrude(logo_depth+eps) lid_logo_profile();
    }
}

module assembly(lift=0) {
    color("LightSlateGray") base();
    color("DarkOrange") translate([0,0,height-groove_d]) gasket(lift==0);
    color("Ivory") translate([0,0,height+lift]) lid();
    if (show_inlay) color("#10783e")
        translate([0,0,height+lid_t-logo_depth+lift])
            import("../../router-heltec/stl/router-heltec-logo-inlay.stl",convexity=10);
    if (lift==0) clamps() clamp_screw();
}

if (part=="mounted") mounted();
else if (part=="bracket") translate([0,0,6]) bridge_bracket();
else if (part=="metal-bracket") translate([0,0,6]) metal_bracket();
else if (part=="welded-plate") translate([0,0,111]) rotate([0,-90,0]) plate(true);
else if (part=="plate") translate([0,0,108]) rotate([0,-90,0]) plate();
else if (part=="beam" || part=="beam-15" || part=="beam-35") translate([0,0,6]) rotate([90,0,0]) beam();
else if (part=="base") base();
else if (part=="base-lora") base(wifi=false);
else if (part=="base-three") base(spares=true);
else if (part=="base-lora-three") base(wifi=false,spares=true);
else if (part=="rail-base") base(false);
else if (part=="lid") translate([0,0,lid_t]) rotate([180,0,0]) lid();
else if (part=="gasket" || part=="gasket-closed") gasket(part=="gasket-closed");
else if (part=="track-test") translate([60.5,0,0]) bolt_track();
else if (part=="port-test") port_test();
else if (part=="radar-test") radar_test();
else if (part=="assembly") assembly();
else if (part=="exploded") assembly(40);
else if (part!="fixture") assert(false,str("Unknown part ",part));
