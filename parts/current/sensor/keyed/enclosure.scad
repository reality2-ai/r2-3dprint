use <../src/sensor_warning.scad>
use <pockets.scad>
// Keep the current shell, logo recess, posts and solar sockets. Replace
// the six integral hooks with the removable clip pattern on a plain lid.
include <../integral/case.scad>
module stations() {}
module shell_blank(b14) {
    difference() {
        base(wifi=!b14,link=!b14,columns=false);
        clip_seats();
        // Above the sensor nut, inset from the left solar release.
        if (!b14) let(z=43.4)
            translate([-10,-body.y/2+(height-z)*draft,z])
                rotate([90+draft_angle,0,0]) sensor_warning(.6);
    }
}

// Side entry only. The 17 mm throat is narrower than the flared head.
// The two shoulders are outside the dry wall. Leave 2.5 mm end stops.
module slide_cuts(){
    for(s=[-1,1]) scale([s,s,1]) for(x=slide_x)
        yz_profile(x,16,[[80.5,29],[85,29],[85,34],[90,34],
                         [90,51],[85,51],[85,56],[80.5,56]]);
}
