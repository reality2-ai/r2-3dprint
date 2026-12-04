// DFR1195 replacement holder for the existing Heltec router base.
// Use the matching no-window lid; USB-C faces the right cable bay.
// Four corner screws retain the PCB. Remove the Heltec and GPS holders first.
// Official PCB: 73 x 45 x 1.6, mounting centres 66 x 38 mm.
// Screen/connector/header envelopes inherit the original router's estimates.
use <router_heltec_case.scad>

part="adapter"; // [adapter, lid, service, closed, assembly, section, cable]
$fn=64;
eps=0.02;
iface=router_holder_interface();
mount_z=iface[0];
mounts=iface[1];
gps_bosses=iface[2];
lid_z=iface[6];
lid_thickness=iface[7];
pilot=iface[8];
plate=3;
rail=8;
pcb_size=[73,45,1.6];
pcb_bottom=20.4; // same as original router; tall pin headers need lid clearance
origin=[85,65]; // PCB rotated 90 degrees: X=40..85, Y=65..138
holes=[for(x=[3.5,69.5],y=[3.5,41.5]) [x,y]];
function case_point(p) = [origin[0]-p[1],origin[1]+p[0]];
post_points=[for(p=holes) case_point(p)];
seat=pcb_bottom-mount_z;
usb_projection=20; // provisional rigid body portion of the measured 40 mm run
usb_to_bend=40; // user: connected plug plus cable to the bend is about 4 cm
usb_width=12;
usb_height=8;
cable_diameter=4;
bend_radius=8; // modelled centreline radius, verify against actual cable
usb_y=origin[1]+45.8;
bend_x=origin[0]+usb_to_bend;
cable_z=pcb_bottom+2.6;
print_origin=[min([for(p=post_points) p[0]])-rail/2,
              min([for(p=post_points) p[1]])-rail/2];

module radio_frame(z=0) { translate([origin[0],origin[1],z]) rotate([0,0,90]) children(); }
module link2d(a,b) { hull() for(p=[a,b]) translate(p) circle(d=rail); }
module frame_outline() {
    // Perimeter rails and two cross-members over the existing cradle bosses.
    for(i=[0,2]) link2d(post_points[i],post_points[i+1]);
    for(j=[0,1]) link2d(post_points[j],post_points[j+2]);
    for(p=mounts) link2d([post_points[1][0],p[1]],[post_points[0][0],p[1]]);
}
module adapter_case_xy() {
    difference() {
        union() {
            linear_extrude(plate) frame_outline();
            for(p=post_points) translate([p[0],p[1],plate-eps]) {
                // Inset the root 0.1 mm inside the rail outline: coincident
                // 2D/3D circular edges otherwise produce microscopic slivers.
                cylinder(d1=7.8,d2=6,h=4+eps);
                translate([0,0,4]) cylinder(d=6,h=seat-plate-4+eps);
            }
        }
        // Existing tall GPS bosses remain in the case; give them 0.6 mm space.
        for(p=gps_bosses) translate([p[0],p[1],-eps]) cylinder(d=9.2,h=seat+1);
        for(p=mounts) translate([p[0],p[1],-eps]) cylinder(d=2.8,h=plate+1);
        for(p=post_points) translate([p[0],p[1],seat-7]) cylinder(d=pilot,h=8);
    }
}
module adapter() { translate([-print_origin[0],-print_origin[1],0]) adapter_case_xy(); }
module installed_adapter() { translate([0,0,mount_z]) adapter_case_xy(); }
module radio_pcb() {
    radio_frame(pcb_bottom) difference() {
        cube(pcb_size);
        for(p=holes) translate([p[0],p[1],-eps]) cylinder(d=3,h=pcb_size[2]+2*eps);
    }
}
module radio_components() {
    radio_frame(pcb_bottom+pcb_size[2]) {
        color("silver") prism(41.5,-1,0,9,7,3.5);
        color("#303538") prism(8,1,0,31,43,3);
        color("#508999") prism(14,2.5,3,22,11,1);
        color("#d1c174") prism(62,11,0,9,27,8.5);
        color("#567b4e") prism(54,0,0,8,8,8.5); // battery terminal envelope
    }
    // Provisional 3 mm solder tails beneath the tall GPIO header.
    radio_frame(pcb_bottom-3) prism(62,11,0,9,27,3);
}
module radio() { color("#303538") radio_pcb(); radio_components(); }
module pi_only() {
    // This case's existing Pi envelope, excluding Heltec/GPS and bulkheads.
    intersection() { hardware(); prism(0,0,0,140,65,40); }
}
module screws() {
    for(p=post_points) color("silver") translate([p[0],p[1],pcb_bottom+pcb_size[2]]) {
        cylinder(d=4.5,h=1.7);
        translate([0,0,-6]) cylinder(d=2.5,h=6);
    }
    for(p=mounts) color("silver") translate([p[0],p[1],mount_z+plate]) {
        cylinder(d=4.5,h=1.7);
        translate([0,0,-6]) cylinder(d=2.5,h=6);
    }
}
module cable_segment(a,b) { hull() for(p=[a,b]) translate(p) sphere(d=cable_diameter,$fn=24); }
function arc_points(cx,cy,a0,a1,r=bend_radius) =
    [for(i=[0:12]) let(a=a0+(a1-a0)*i/12) [cx+r*cos(a),cy+r*sin(a),cable_z]];
function cable_points() = concat(
    [[origin[0]+usb_projection,usb_y,cable_z]],
    arc_points(bend_x,usb_y-bend_radius,90,0),
    arc_points(bend_x,60,0,-90),
    [[121,52,cable_z]]);
module cable_wire() {
    points=cable_points();
    for(i=[0:len(points)-2]) cable_segment(points[i],points[i+1]);
}
module usb_plugs() {
    // Radio plug meets the PCB edge and projects into the right cable bay.
    prism(origin[0],usb_y-usb_width/2,pcb_bottom+pcb_size[2]-1,
          usb_projection,usb_width,usb_height);
    prism(97,46,18.5,24,12,9); // Pi upper internal USB-A
}
module cables() { color("#444444") { usb_plugs(); cable_wire(); } }
module scene(closed=false,explode=0) {
    color("#d8ddd9") base();
    color("#aebdb4") installed_covers();
    pi_only(); antenna_fittings();
    color("#839eab") installed_adapter();
    radio(); screws(); cables();
    if(closed) color("#e6e8df") translate([0,0,lid_z+explode]) lid(window=false);
}
module mechanical_obstacles() {
    base(); translate([0,0,lid_z]) lid(window=false); installed_covers();
    pi_only(); antenna_fittings(); wifi_envelope();
}

assert(seat>plate+7,"Post must have solid material below its blind pilot");
assert(pcb_bottom+pcb_size[2]+8.5<=lid_z-1,"Headers need at least 1 mm lid clearance");
assert(usb_to_bend>=40,"Reserve the user-measured plug and cable length before bending");
assert(usb_projection<usb_to_bend,"Straight cable must extend beyond plug body");

if(part=="adapter") color("#839eab") adapter();
else if(part=="lid") lid(window=false);
else if(part=="service") scene();
else if(part=="closed") scene(true);
else if(part=="assembly") scene(true,25);
else if(part=="section") intersection() { scene(true); prism(0,95,0,140,12,50); }
else if(part=="cable") { color("#839eab") installed_adapter(); radio(); cables(); }
else if(part=="fit-interference") intersection() {
    union() { installed_adapter(); radio(); }
    mechanical_obstacles();
}
else if(part=="board-interference") intersection() { installed_adapter(); radio(); }
else if(part=="cable-interference") union() {
    intersection() { cables(); union() { mechanical_obstacles(); installed_adapter(); } }
    intersection() { cable_wire(); radio(); }
    intersection() { usb_plugs(); radio_pcb(); }
}
else if(part=="screw-access") intersection() {
    // Driver access with lid removed: case screws before PCB, board screws after.
    union() {
        for(p=post_points) translate([p[0],p[1],pcb_bottom+pcb_size[2]+1.8]) cylinder(d=7,h=30);
        for(p=mounts) translate([p[0],p[1],mount_z+plate+1.8]) cylinder(d=7,h=40);
    }
    union() { base(); installed_adapter(); pi_only(); antenna_fittings(); }
}
else if(part=="lid-window-void") difference() {
    // A slice across the old aperture must be completely filled in the new lid.
    translate([iface[4][0]-iface[5][0]/2,iface[4][1]-iface[5][1]/2,1.4])
        cube([iface[5][0],iface[5][1],0.2]);
    lid(window=false);
}
else if(part=="parameters") echo(adapter_parameters=[
    mount_z,plate,pcb_bottom,origin,mounts,post_points,
    lid_z-(pcb_bottom+pcb_size[2]+8.5),usb_projection,usb_to_bend,
    bend_radius,print_origin,cable_points()]);
