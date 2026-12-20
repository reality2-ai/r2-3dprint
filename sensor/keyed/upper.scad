// Plate 3 for the keyed assembly. Panel coordinates are shared with the
// original integral risers. The high (bridge) end of the frame is at -X.
include <../integral/case.scad>
keeper_span = 10;
rail_leaf = 3.4;
rail_toe = 85.25;
module upper_frame(){
    difference(){
        snap_frame();
        for(y=[-70.5,70.5]) translate([0,y,0]){
            // Shallow seats guide the two clips sideways. Blind steps at
            // the tips retain them before the panel slides over their tops.
            block(-86,-66.2,-5.25,5.25,12.8,15);
            // Extend beyond the nose for fingernail access after rail removal.
            block(-71.5,-67.1,-5.25,5.25,11.45,15);
            block(-67.2,-60.5,-3.25,3.25,11.45,15);
        }
        // Open the full height of the old 0.1 mm skin over the rail seats.
        p105_sides() block(38.65,45.35,84.8,88,9.1,15);
    }
}
module keeper(){
    // Side print. The bottom jaw stops the existing riser tab dropping.
    // The flexible upper arm has a 1 mm catch and a ramp on its nose.
    rotate([90,0,0]) linear_extrude(keeper_span,center=true)
        polygon([[-94,-8.25],[-92.8,-9.45],[-82,-9.45],[-81,-8.45],
                 [-81,-6.95],[-81.9,-6.05],[-89.7,-6.05],[-90.45,-5.3],
                 [-90.45,11.7],[-89.15,13],[-71.22,13],[-71.22,11.8],
                 [-69.3,11.8],[-67.9,13.2],[-66.6,13.2],[-66.6,15.5],
                 [-67.5,16.4],[-92.8,16.4],[-94,15.2]]);
}
module firm_rail(){
    // Keep the panel lands and hook faces unchanged. Replace the leaf
    // within the existing window, retaining the two end anchors.
    difference(){
        snap_rail();
        translate([42,0,0]) block(-40,40,85,92,9.4,13.7);
    }
    root=91.5-rail_leaf;
    translate([42,0,9.55]) linear_extrude(4)
        polygon([[-41,91.5],[41,91.5],[41,87.25],[40,87.25],[38,root],
                 [4,root],[3.15,root-.6],[3.15,rail_toe],[-3.15,rail_toe],
                 [-3.15,root-.6],[-4,root],[-38,root],[-40,87.25],[-41,87.25]]);
}
if(model=="upper-frame") translate([0,0,14]) rotate([180,0,0]) upper_frame();
if(model=="panel-rail") rotate([0,0,45]) translate([0,0,91.5]) rotate([-90,0,0])
    translate([-18,0,-23.8]) firm_rail();
if(model=="keeper") translate([87,3.5,keeper_span/2]) rotate([90,0,0]) keeper();
