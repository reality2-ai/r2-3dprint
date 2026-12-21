// Common outward mount for all three riser angles. No unused cross channels or screw marks.
// Both riser latches run along the print bed. Free ends extend past the
// edges for access. Only the straight dovetail sections carry uplift.
module leaf_profile(points){
    rotate([90,0,0]) linear_extrude(2*riser_half,center=true) polygon(points);
}
module snap_beam(){
    difference(){
        compact_beam_blank();
        // At 45° the vertical end extends almost 59 mm along the head.
        // Stop at the leaf root to keep the full upper release free.
        if(tilt==45) panel_plane() block(-65,-41,-8,8,-22,1);
    }
    translate([0,0,73]){
        spacer_key();
        leaf_profile([[49,.6],[71,.6],[73,-2],[73,-7.05],[75,-7.25],[76.5,-7.25],[77.73,-5.57],
                      [77.73,.6],[85,.6],[86,1.6],[86,4.8],[83,4.8],[82,3.2],
                      [55,3.2],[52,5],[49,5]]);
    }
    panel_plane(){
        p105_head(-39,78);
        // The top tooth has two shoulders because the upper slide is open
        // at both ends. Hold it down for the last few mm of engagement.
        leaf_profile([[-38,-.7],[-71.87,-.7],[-71.87,8.12],[-75.65,8.12],[-76.63,6.6],[-76.63,-.7],
                      [-89,-.7],[-90,-1.7],[-90,-5.4],[-87,-5.4],[-86,-3.5],
                      [-45,-3.5],[-41,-6],[-38,-6]]);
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
// A double-ended spring bends symmetrically, so the lug can retain a
// full square shoulder on both faces. The outside face prints on the bed.
module grip_window(outside,inside,z,h){
    block(-40,40,inside,outside+1,z-h/2-.7,z+h/2+.7);
    for(s=[-1,1]) scale([s,1,1]) block(3.8,12,max(inside,outside-7),outside+1,z-h/2-3,z-h/2-.6);
}
module grip(outside,tip,z,h){
    root=outside-2.6; anchor=max(root-2,tip+1.95);
    translate([0,0,z-h/2]) linear_extrude(h)
        polygon([[-41,outside],[41,outside],[41,anchor],[40,anchor],[38,root],
                 [4,root],[3.15,root-.8],[3.15,tip],[-3.15,tip],[-3.15,root-.8],
                 [-4,root],[-38,root],[-40,anchor],[-41,anchor]]);
}
// Both legs lock at the trailing edge of their own socket. Leave the
// receivers unchanged so the shoes can also go on the first four-tab case.
module shoe_lock(edge) {
    // Flat spring printed on the bed. Keep the lower pull clear of LoRa.
    x=edge-.20;
    inner=edge>0;
    block(x-8.4,x,96.4,99,56.8,77);
    block(x-(inner?4.9:8.4),x,96.4,99,47,57);
    block(x-(inner?4.9:8.4),x,86.35,98,50,57);
    block(x-8.4,x,86.35,98,56.8,58);
    block(x-(inner?4.9:8.4),x,93.8,99,47,50.3);
}
module snap_shoe(){
    difference(){
        solar_shoe(screws=false);
        grip_window(99,88.2,86,4.4);
        // Separate the inner spring from the shoulder of the right leg.
        block(slide_inner-9.3,slide_inner+.20,88.95,100,48,76);
        // The short-end lid spring passes below this gusset during entry.
        block(-40,-10,88.95,91.8,62.5,74.5);
    }
    // Fill the previously unused depth of the receiver, with a 45 degree
    // lead-in. Leave 0.16 mm each side and 0.20 mm under the sloped roof.
    for(x=slide_x)
        yz_profile(x,slide_span-.2,[[80.66,29.5],[84.24,33.08],[84.24,38.16],
                 [89.5,38.16],[89.5,53.8],[80.66,44.96]]);
    grip(99,86.45,86,4.4);
    for(edge=[-slide_outer,slide_inner]) shoe_lock(edge);
    block(-52.3,-41,96.4,99,76,81);
}
module snap_rail(){
    difference(){
        p105_rail(screws=false);
        translate([42,0,0]) grip_window(91.5,87.1,11.55,4);
    }
    // Keep the P105 nominally centred. With the identical opposite rail
    // the opening is 225 x 149.9 x 4.4, including panel and print allowance.
    block(-95.5,131.5,74.95,76,21.5,27);
    block(-95.5,131.5,68,76,26.4,27);
    for(x=[-95.5,130.5]) block(x,x+1,54,76,17,30.6);
    translate([42,0,0]) grip(91.5,85.45,11.55,4);
}
