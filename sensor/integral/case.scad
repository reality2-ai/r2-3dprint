// B14 and B16 bench trial, integral catches on the lid, shoes, risers and rails.
fixture=true;
include <../src/sensor_box.scad>
model="B16";
module clamps() {}
module skirt_drains(){
    for(xy=[[rim_size.x/2+1.5,43],[24,rim_size.y/2+1.5]])
        four(xy) translate([0,0,flare_z]) cylinder(r=3,h=height-flare_z+eps);
}
module slide_cuts() {
    for(s=[-1,1]) scale([s,s,1]) for(x=slide_x)
        yz_profile(x,16,[[80.5,29],[84.4,29],[84.4,38],[90,38],[90,54.5],[80.5,45]]);
}
module stations(){
    for(a=[0,180]) rotate(a) {
        // Keep the toes beyond the M10 track roofs on the bridge side.
        for(y=[-61,61]) translate([61,y,0]) scale([1,y>0?-1:1,1]) children();
    }
}
module shell(b14){
    difference(){
        base(wifi=!b14,link=!b14);
        stations() block(-1.85,3,-5.2,5.2,58,63.2);
    }
}
// Local X points outward. The cantilever runs along Y, in the layer plane.
// Shorten the skirt only at the catch to clear the diagonal gusset.
module lid_spring(){
    translate([0,0,63.2]) linear_extrude(9.8) polygon([
        [3.2,-6],[5.1,-6],[5.1,26],[4.4,28],[1.1,28],
        [1.1,24],[2.45,24],[3.2,23.25]]);
    // Attach on the outside of the drip skirt. Keep the top flat.
    block(1,4.4,24,28,65,73);
    rotate([90,0,0]) linear_extrude(9,center=true)
        polygon([[3.2,65.95],[.4,63.15],[-1.15,63.15],[-1.15,62.15],
                 [1.8,59.2],[4.4,59.2],[5.1,59.9],[5.1,63.4],[3.3,63.4]]);
    // Fingernail ledge with two raised grip ribs, growing from the print bed.
    block(4.9,7,-6,6,69.8,73);
    for(y=[-2,2]) block(5,5.8,y-.55,y+.55,63.6,70);
}
module cap(mark=true){
    difference(){
        translate([0,0,height]) if(mark) lid(.4,true); else lid_blank();
        stations() block(.2,2.9,-6.5,8,62,66.3);
    }
    stations() lid_spring();
}
if(model=="B14" || model=="B16") shell(model=="B14");
if(model=="lid") translate([0,0,73]) rotate([180,0,0]) cap();
if(model=="closed"){
    color("Teal") shell(false);
    color("Ivory") cap();
}
include <slides.scad>
if(model=="shoe") translate([0,0,99]) rotate([-90,0,0]) snap_shoe();
if(model=="carrier") snap_deck();
if(model=="beam") translate([0,0,riser_half]) rotate([90,0,0]) snap_beam();
if(model=="frame") translate([0,0,14]) rotate([180,0,0]) snap_frame();
if(model=="rail") rotate([0,0,45]) translate([0,0,91.5]) rotate([-90,0,0])
    translate([-18,0,-23.8]) snap_rail();

// Build the same lid in two passes for older CGAL releases.
if(model=="plain") translate([0,0,73]) rotate([180,0,0]) cap(false);
if(model=="mark") translate([0,0,.4]) rotate([180,0,0]) rotate([0,0,logo_turn])
    linear_extrude(.4+eps) lid_mark(true);
