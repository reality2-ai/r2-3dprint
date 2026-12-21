// Independent tool-free prototype. Reuse the source shells, omitting the
// eight lid bosses and their bores only in this file's inclusion scope.
fixture=true;
include <../src/sensor_box.scad>
module clamps() {}
module skirt_drains() {
    // Keep the flutes away from the new long-edge clip seats at y=62.
    for(xy=[[rim_size.x/2+1.5,45],[23,rim_size.y/2+1.5]])
        four(xy) translate([0,0,flare_z]) cylinder(r=3,h=height-flare_z+eps);
}
model="B16"; // [B14,B16,lid,clasp,pin,closed,open,shoe,carrier,beam,frame,rail]
gap=0.25;
catch_width=12;
end_offset=2;
// Local +X is radially outwards, Z is height above the print bed.
module positions() {
    for(a=[0,180]) rotate([0,0,a]) {
        for(y=[-62,0,62]) translate([61,y,0]) children();
        translate([end_offset,85.5,0]) rotate([0,0,90]) children();
    }
}
module strip(width, section) {
    rotate([90,0,0]) linear_extrude(width,center=true) polygon(section);
}
module pocket() {
    // A blind opening outside the gasket, below the rim.
    // The raised back of the slot catches the toe of the clip.
    strip(catch_width+2*gap,[[-5.2,58.8],[3,58.8],[3,62.15],[-.9,62.15],
        [-1.35,62.6],[-5.2,62.6]]);
}
module clasp() {
    // Flat print, so the C bends in the extrusion plane. Slide the toe into
    // the slot, squeeze the lid and push over the bevel to the detent.
    // A 0.05 running gap gives 0.75 mm nominal tube compression at rest.
    strip(catch_width,[
      [-4.85,59.95],[6,59.95],[7.6,61.55],[7.6,63.2],[6.1,63.2],
      [6.1,72.1],[7.6,72.1],[7.6,73.9],[6.1,75.4],[-6.4,75.4],
      [-7.2,74.6],[-7.2,74.05],[-3.2,73.05],[2.2,73.05],
      [2.85,72.4],[2.85,62.95],[2,62.1],[-1.35,62.1],
      [-1.85,62.6],[-3.7,62.6],[-4.85,61.45]]);
}
// The same fork fits all ten solar locks. Head underside is the z=0 datum.
module fork() {
    w=1.8;
    peak=2.46;
    head=5;
    thick=2.4;
    split=.65;
    d=13.6;
    h=2.65;
    strip(thick,concat(
        [[-head+.45,h],[head-.45,h],[head,h-.45],[head,.3],[head-.3,0],[w,0]],
        [[w,-d+.85],[peak,-d],[peak,-d-.25],[w-.16,-d-1.6],[split,-d-1.6],
         [split,-2.5],[0,-2.05],[-split,-2.5],[-split,-d-1.6],[-w+.16,-d-1.6],
         [-peak,-d-.25],[-peak,-d],[-w,-d+.85],[-w,0],[-head+.3,0],[-head,.3],[-head,h-.45]]));
}
module quick_base(b14=false) {
    difference() {
        base(wifi=!b14,link=!b14);
        positions() pocket();
        // Two lower shoe catches stop in the solid exterior buttresses.
        for(a=[0,180]) rotate([0,0,a])
            translate([slide_lock_x,99,57.5]) rotate([-90,0,0]) keyway();
    }
}
module keyway() {
    block(-2.05,2.05,-1.45,1.45,-15.65,.3);
    block(-2.72,2.72,-1.55,1.55,-15.5,-12.75);
}
module quick_lid() {lid(.4,true);}
if(model=="B14" || model=="B16") quick_base(model=="B14");
else if(model=="lid") translate([0,0,lid_t]) rotate([180,0,0]) quick_lid();
else if(model=="clasp") translate([0,67.675,6]) rotate([90,0,0]) clasp();
else if(model=="pin") translate([0,0,1.2]) rotate([90,0,0]) fork();
else if(model=="closed" || model=="open") {
    opened=model=="open";
    color("Teal") quick_base();
    color("DarkOrange") translate([0,0,height-groove_d]) gasket(!opened);
    color("Ivory") translate([0,0,height+(opened?35:0)]) quick_lid();
    color("Orange") positions() translate([opened?17:0,0,0]) clasp();
    color("Silver") four(seat_xy) translate([0,0,pcb_top]) {
        cylinder(d=5.5,h=3);
        translate([0,0,-10]) cylinder(d=3,h=10);
    }
}
else if(model=="shoe") translate([0,0,99]) rotate([-90,0,0]) difference(){
    solar_shoe();
    for(xz=[[slide_lock_x,57.5],[0,deck_z+4]])
        translate([xz.x,99,xz.y]) rotate([-90,0,0]) keyway();
}
else if(model=="carrier") difference(){
    carrier();
    for(a=[0,180]) rotate([0,0,a]) translate([0,99,4]) rotate([-90,0,0]) keyway();
    // The same pin seats apply to outward, left and right tilts.
    for(a=[0,90,-90]) rotate([0,0,a]) for(y=[-70.5,70.5])
        translate([46.5,y,18]) rotate([0,0,90]) keyway();
}
else if(model=="beam") translate([0,0,riser_half]) rotate([90,0,0]) difference(){
    beam();
    translate([46.5,0,79]) rotate([0,0,90]) keyway();
    panel_plane() translate([-18,0,14]) keyway();
}
else if(model=="frame") translate([0,0,14]) rotate([180,0,0]) difference(){
    p105_frame();
    p105_sides() translate([42,91.5,10]) rotate([-90,0,0]) keyway();
    for(a=[0,90,-90]) rotate([0,0,a]) for(y=[-70.5,70.5])
        translate([-18,y,14]) keyway();
}
else if(model=="rail") rotate([0,0,45]) translate([0,0,91.5]) rotate([-90,0,0])
    translate([-18,0,-23.8]) difference(){
        p105_rail();
        translate([42,91.5,10]) rotate([-90,0,0]) keyway();
    }
else assert(false,model);
