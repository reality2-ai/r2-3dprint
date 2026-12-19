// Both sockets are 12.8 mm wide. Carry the same side faces through
// the riser web and both keys so the entire side prints on the bed.
riser_half = 6.4 - 0.2;
module p105_head(x,length) {
    w = riser_half;
    n = w-2.6;
    yz_profile(x,length,[[-n,-.5],[n,-.5],[n,1],[w,3.6],
                         [w,6],[-w,6],[-w,3.6],[-n,1]]);
}
p105_track_depth = 6.45;
module p105_track(x,length) {
    yz_profile(x,length,[[-3.85,-1],[3.85,-1],[3.85,.8],[6.4,3.35],
                         [6.4,p105_track_depth],[-6.4,p105_track_depth],[-6.4,3.35],[-3.85,.8]]);
}
// P105 R9C, long dimension outboard. Print the frame with the panel face down.
// Both in-plane headings share one ring and the same keyed spacer pair.
// One rail turned end-for-end fits the opposite edge.
// Recess the screw size in the underside, clear of the dovetails and pads.
module screw_mark() {
    translate([0,0,.4]) rotate([180,0,90]) linear_extrude(.4+eps)
        text("M3x16",size=3.5,font="Liberation Sans:style=Bold",halign="center",valign="center");
}
module p105_sides() {
    for(a=[0,180]) translate([18,0,0]) rotate([0,0,a]) translate([-18,0,0]) children();
}
module p105_frame() {
    pitch_half = 70.5;
    difference() {
        linear_extrude(14) difference() {
            offset(r=3) square([162,168],center=true);
            offset(r=12) square([92,92],center=true);
        }
        for(a=[0,90]) rotate([0,0,a]) for(y=[-pitch_half,pitch_half]) {
            translate([0,y,0]) p105_track(-90,180);
            for(x=a==0?[-18]:[-18,18]) translate([x,y,0]) {
                translate([0,0,5]) cylinder(d=3.6,h=10);
                translate([0,0,9.5]) cylinder(d=6.6,h=5);
            }
        }
        // Open each crossing out to the corner at the dovetail floor.
        // On the entry side retain the rail hook ramp beyond Y = ±80.
        for(sx=[-1,1],sy=[-1,1]) scale([sx,sy,1])
            block(pitch_half,90,pitch_half,sx>0 ? 80 : 90,-1,p105_track_depth);
        for(s=[-1,1]) scale([1,s,1])
            yz_profile(-47,133,[[80,-1],[88,-1],[88,5],[84,5],[80,9]]);
        // M3 x 16 side locks cross 4.5 mm before the thread. Leave 2 mm
        // beyond the tip. The pilot passes above the dovetail roof.
        p105_sides() translate([42,87,10]) rotate([-90,0,0]) blind_pilot(0,13.5);
        translate([-80.5,0,0]) screw_mark();
    }
}

// Print with the uninterrupted outer wall on the bed. Each lip grows
// vertically. Only the short hook needs a 45-degree transition.
rail_gap = 0.25; // per running face against the existing 14 mm frame
module p105_rail(screws=true) {
    wall_y = 87 + rail_gap;
    seat_z = 14 + rail_gap;
    hook_y = 80 + rail_gap;
    hook_z = 5 - rail_gap;
    difference() {
        union() {
            block(-98.5,134.5,wall_y,91.5,17,30.6);
            block(-98.5,134.5,63,88,17,22);
            block(-98.5,134.5,75.2,88,21,27.5);
            block(-98.5,134.5,68,88,26.6,30.6);
            for(x=[-98.5,131]) block(x,x+3.5,54,88,17,30.6);
            // Capture both shoulders along 129.2 mm. Leave clear ends
            // so the complete rail fits diagonally on the A1 mini.
            translate([0,91.5,0]) rotate([90,0,0]) linear_extrude(91.5-wall_y)
                polygon([[-63,17.5],[-46.6,.4],[82.6,.4],[99,17.5]]);
            // Bear directly above the hook. Keep the 3 mm gap elsewhere
            // for the junction box and preserve the panel and screw datums.
            block(-46.6,82.6,76,88,seat_z,18);
            // Offset the frame's 45-degree face by the same normal gap.
            ramp = 89 - sqrt(2)*rail_gap;
            yz_profile(-46.6,129.2,[[hook_y,.4],[89,.4],[89,hook_z],
                                     [ramp-hook_z,hook_z],[hook_y,ramp-hook_y]]);
        }
        if (screws) translate([42,92,10]) rotate([90,0,0]) cylinder(d=3.6,h=6);
    }
}
module p105_print_rail() {
    rotate([0,0,45]) translate([0,0,91.5]) rotate([-90,0,0])
        translate([-18,0,-23.8]) p105_rail();
}
module p105_plate(turn) {
    color("Teal") p105_frame();
    color("DarkSlateGray") p105_sides() p105_rail();
    color("Silver") {
        rotate([0,0,turn]) for(y=[-70.5,70.5]) translate([-18,y,9.5]) {
            cylinder(d=5.5,h=3);
            translate([0,0,-16]) cylinder(d=3,h=16);
        }
        p105_sides() translate([42,91.5,10]) rotate([-90,0,0]) through_retainer(4.5);
    }
    color("MidnightBlue") translate([18,0,22]) linear_extrude(3.6)
        offset(r=12.7) square([197.6,122.6],center=true);
    color("DimGray") translate([38,-15,17]) cube([30,30,5]);
}
