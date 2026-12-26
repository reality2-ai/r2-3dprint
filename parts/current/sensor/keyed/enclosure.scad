use <../src/sensor_warning.scad>
use <pockets.scad>
// Keep the current shell, posts and solar sockets. Replace
// the six integral hooks with the removable clip pattern on a plain lid.
include <../integral/case.scad>
module stations() {}

// The two -X flutes would terminate inside the M10 track roofs.
// Leave the bridge face solid and keep only the six open outlets.
module skirt_drains() {
    for (s=[-1,1]) {
        translate([rim_size.x/2+1.5,s*43,flare_z])
            cylinder(r=3,h=height-flare_z+eps);
        for (x=[-24,24]) translate([x,s*(rim_size.y/2+1.5),flare_z])
            cylinder(r=3,h=height-flare_z+eps);
    }
}

// The existing tree is 1.2 mm thick. Limit seating to that depth on
// broad parts of the artwork. The remaining 0.4 mm accommodates glue
// and roughness in the upright print. All distances normal to the face.
tree_depth=1.6;
function tree_seat() = front_thickness;
module front_mark() {
    on_front(tree_depth) difference() {
        linear_extrude(tree_depth+.04)
            offset(delta=.26) front_profile();
        for (p=[[0,-20],[0,-12],[0,3],[0,20.7],[-18.7,1.54],[18.7,1.54]])
            translate([p.x,p.y,-eps]) cylinder(d=1.8,h=tree_depth-front_thickness+eps);
    }
}

// Back the blind cut from the floor upwards, tapering into the inner wall.
// 3 mm shell + 0.85 backing - 1.6 recess leaves over 2.2 mm of material.
module tree_backing() {
    on_front(wall+.85)
        translate([0,-25.3,0]) rotate([-90,0,0]) linear_extrude(49.8)
            polygon([[-24,-1],[24,-1],[22,0],[-22,0]]);
}
if (model=="tree-pocket") front_mark();

module shell_blank(b14) {
    difference() {
        union() {
            base(wifi=!b14,link=!b14,columns=false);
            tree_backing();
        }
        clip_seats();
        // Above the sensor nut, inset from the left solar release.
        if (!b14) let(z=43.4)
            translate([-10,-body.y/2+(height-z)*draft,z])
                rotate([90+draft_angle,0,0]) sensor_warning(.6);
    }
}

// Broad stopped dovetails, generated from the shared Python geometry.
// Opposite sides enter in opposite directions. The fitted cradle retains them.
flat_cheeks = true;
module slide_sockets() {
    if(flat_cheeks) for(s=[-1,1]) scale([s,s,1]) import("../tree-solar/socket-cheeks.stl");
    for(s=[-1,1]) scale([s,s,1]) import("../tree-solar/socket-body.stl");
}
module slide_cuts() {
    for(s=[-1,1], x=[-44,46.3]) scale([s,s,1]) translate([x,0,0])
        import("../tree-solar/socket-cut.stl");
}
