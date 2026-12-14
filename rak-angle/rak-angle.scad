// Quick RAK Unify 150 x 100 shelf. Dimensions in mm.
// Print with the radar seating face on the bed. The wall leg hangs DOWN in use.
thickness = 4;
radar_d = 49;             // SEN0676 threaded neck, same clearance as the compact case
wall_t = 5.5;
wall_hole = 5.5;          // through clearance
head_d = 11;              // 90 degree countersink on the driver side
sink_depth = (head_d-wall_hole)/2;
assert(sink_depth > 0 && wall_t-sink_depth >= 2);
wall_pitch = [80,30];
box_pitch = [68.63,74];   // four RAK underside inserts
box_hole = 3.6;
width = 112;
depth = 103;
rear = -55;
drop = 58;
$fn = 64;

module shelf() {
    // Round the two outer corners. The long wall runs parallel to the box.
    linear_extrude(thickness) hull() {
        translate([rear,-width/2]) square([1,width]);
        for(s=[-1,1]) translate([rear+depth-9,s*(width/2-9)]) circle(r=9);
    }
}

module upright() {
    hull() for(s=[-1,1]) {
        translate([rear,s*width/2-(s>0?1:0),0]) cube([wall_t,1,1]);
        translate([rear,s*(width/2-6),drop-6])
            rotate([0,90,0]) cylinder(r=6,h=wall_t);
    }
}

module web(y,w,run) {
    translate([rear+wall_t-1,y,thickness-1]) rotate([90,0,0])
        linear_extrude(w) polygon([[0,0],[run+2,0],[0,run+2]]);
}

difference() {
    union() {
        shelf();
        upright();
        // Continuous inner chamfer and two outside ribs, clear of the driver.
        web(width/2,width,4);
        for(y=[width/2,-width/2+thickness]) web(y,thickness,36);
    }
    translate([0,0,-1]) cylinder(d=radar_d,h=thickness+2,$fn=192);
    for(x=[-1,1],y=[-1,1])
        translate([x*box_pitch.x/2,y*box_pitch.y/2,-1]) cylinder(d=box_hole,h=thickness+2);
    for(s=[-1,1],row=[0,1])
        translate([rear-1,s*wall_pitch.x/2,17+row*wall_pitch.y])
            rotate([0,90,0]) {
                cylinder(d=wall_hole,h=wall_t+2);
                translate([0,0,1+wall_t-sink_depth])
                    cylinder(d1=wall_hole,d2=head_d+2,h=sink_depth+1);
            }
}
