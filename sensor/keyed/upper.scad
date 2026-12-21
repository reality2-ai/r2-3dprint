// Plate 3 for the keyed assembly. Panel coordinates are shared with the
// original integral risers. The high (bridge) end of the frame is at -X.
include <../integral/case.scad>
keeper_span = 10;
rail_leaf = 3.4;
rail_toe = 85.25;
module upper_frame(){
    difference(){
        snap_frame();
        // Orthogonal through tracks let the risers turn underneath the
        // frame. Keep the P105 and cable facing the front in every pose.
        for(s=[-1,1]) translate([70.5*s,0,0]) rotate([0,0,90]){
            p105_track(-90,180);
            for(t=[-1,1]) scale([t,1,1]){
                block(42,90,-6.65,6.65,-1,6.45);
                block(71.65,76.85,-6.65,6.65,6,8.4);
            }
        }
        // Remove the four isolated track ends above the common floor.
        // All hook bearings and both sets of deeper latch seats remain.
        for(sx=[-1,1],sy=[-1,1]) scale([sx,sy,1])
            block(70.5,90,70.5,90,-1,6.45);
        for(y=[-70.5,70.5]) translate([0,y,0]){
            // Terminate the outward track shoulders before the crossing.
            block(42,86,-6.65,6.65,-1,6.45);
        }
        for(s=[-1,1],y=[-70.5,70.5]) translate([0,y,0]) scale([s,1,1]){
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
    // The outer ledge supports an outward tab at its thick end.
    // The inner pad reaches the thinner leaf of a transverse tab.
    // The long jaw goes under the tab, the short sprung arm on top.
    // The flexible upper arm has a 1 mm catch and a ramp on its nose.
    rotate([90,0,0]) linear_extrude(keeper_span,center=true)
        polygon([[-94,-8.25],[-92.8,-9.45],[-65.2,-9.45],[-64,-8.25],
                 [-64,-5.5],[-65,-4.1],[-68,-4.1],[-69.95,-6.05],[-89.7,-6.05],[-90.45,-5.3],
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
