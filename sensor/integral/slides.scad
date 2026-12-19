// Common outward mount for all three riser angles. No unused cross channels or screw marks.
// Both riser latches run along the print bed. Free ends extend past the
// edges for access. Only the straight dovetail sections carry uplift.
module leaf_profile(points){
    rotate([90,0,0]) linear_extrude(2*riser_half,center=true) polygon(points);
}
module snap_beam(){
    compact_beam_blank();
    translate([0,0,73]){
        spacer_key();
        leaf_profile([[49,.6],[71,.6],[73,-2],[73,-6.8],[75,-7],[76.75,-7],[77.6,-5.95],
                      [77.6,.6],[85,.6],[86,1.6],[86,4],[83,4],[82,2.5],
                      [55,2.5],[52,5],[49,5]]);
    }
    panel_plane(){
        p105_head(-39,78);
        // The top tooth has two shoulders because the upper slide is open
        // at both ends. Hold it down for the last few mm of engagement.
        leaf_profile([[-38,-.7],[-72,-.7],[-72,7.85],[-75.8,7.85],[-76.5,6.85],[-76.5,-.7],
                      [-89,-.7],[-90,-1.7],[-90,-4.5],[-87,-4.5],[-86,-2.6],
                      [-45,-2.6],[-41,-6],[-38,-6]]);
    }
}
module snap_deck(){
    difference(){
        union(){
            linear_extrude(12) difference(){
                offset(r=12) square([136,152],center=true);
                offset(r=18) square([74,86],center=true);
            }
            for(s=[-1,1]) scale([s,1,1]) hull(){
                translate([58.5,0,11.8]) linear_extrude(.2)
                    offset(r=2) square([3,118],center=true);
                translate([58.5,0,19.8]) linear_extrude(.2)
                    offset(r=2) square([3,100],center=true);
            }
        }
        for(s=[-1,1]) scale([1,s,1]){
            yz_profile(-90,134,[[88,6.4],[84.7,9.7],[80.8,9.7],[80.8,14],
                               [92,14],[92,6.4]]);
            block(-3.35,3.35,86.2,90,.9,6.3);
            translate([0,70.5,12]){
                foot_channel();
                block(52,83,-6.65,6.65,-5.5,2);
                block(72.55,77.95,-6.65,6.65,-7.55,-5);
            }
        }
    }
}
module snap_frame(){
    difference(){
        linear_extrude(14) difference(){
            offset(r=3) square([162,168],center=true);
            offset(r=12) square([92,92],center=true);
        }
        for(s=[-1,1]) scale([1,s,1]){
            translate([0,70.5,0]){
                p105_track(-90,180);
                block(-86,-42,-6.65,6.65,-1,6.45);
                block(-76.85,-71.65,-6.65,6.65,6,8.4);
            }
            yz_profile(-47,133,[[80,-1],[88,-1],[88,5],[84,5],[80,9]]);
        }
        p105_sides() block(38.65,45.35,85.2,88,9.1,13.9);
    }
}
// Cantilever cut through the outside face of each shoe or rail. Both print
// face-down. The deep square lug is on the free end, directly over the bed.
module latch_window(outside,inside,z,h){
    block(-29,10,inside,outside+1,z-h/2-.7,z+h/2+.7);
}
module side_latch(outside,seat,z,h){
    translate([0,0,z-h/2]) linear_extrude(h)
        polygon([[-30,outside], [6,outside],[6,outside-1.8],[3,outside-2.4],
               [3,seat-.4],[2.28,seat-1.25],[-3,seat-1.25],[-3,outside-3],[-4.2,outside-1.8],
               [-26,outside-1.8],[-29,outside-3.8],[-30,outside-3.8]]);
}
module snap_shoe(){
    difference(){
        solar_shoe(screws=false);
        translate([0,0,86]) latch_window(99,88.2,0,4.4);
    }
    // Keep the 8.25 mm entry stroke. Take up play at the bearing faces
    // while leaving 0.30 mm at the heel and 0.42 mm under the 45° roof.
    for(x=slide_x)
        yz_profile(x,slide_key_w,[[80.8,32.8],[84.1,37.7],[84.1,38.3],
                 [89.5,38.3],[89.5,53.58],[80.8,44.88]]);
    side_latch(99,88,86,4.4);
    // Flexible trailing hook. Pull away from the wall to release the shoe.
    block(-52,-41,97.2,99,75,81);
    block(-52,-43.85,97.2,99,51,78);
    block(-52,-43.6,87,98,54.5,60.5);
    block(-52,-43.85,94,99,51,54.6);
}
module snap_rail(){
    difference(){
        p105_rail(screws=false);
        translate([42,0,0]) latch_window(91.5,87.1,11.55,3.8);
    }
    // Keep the P105 nominally centred. With the identical opposite rail
    // the opening is 225 x 149.9 x 4.4, including panel and print allowance.
    block(-95.5,131.5,74.95,76,21.5,27);
    block(-95.5,131.5,68,76,26.4,27);
    for(x=[-95.5,130.5]) block(x,x+1,54,76,17,30.6);
    translate([42,0,0]) side_latch(91.5,87,11.55,3.8);
}
