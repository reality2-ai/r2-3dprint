// MarikoNode 73 solar cable entry. Millimetres. Print two identical halves.
// Floor outside Z=0. +Z points into the housing. Display hardware only in assembly.
part = "assembly"; // [assembly,exploded,half,coupon,pair]
jacket = 3.2;       // trial only, measure the actual round jacket
jacket_slop = .4;   // diametral clearance, not a compression seal
key_slop = .22;     // per side
snap_r = 6.85;      // retention radius in a 12.8 hole
$fn = 96;

module clip_key(play=0) {
    // The rails slide axially. Rotate the second half 180 degrees.
    // For a clearance cut, mirror across the split using the mating pose.
    translate([7.7,0,-7.2-play])
        linear_extrude(7.2+2*play)
            offset(delta=play)
                polygon([[-.82,.45],[.82,.45],[.82,-.3],[1.42,-1.95],
                         [1.24,-2.15],[-1.24,-2.15],[-1.42,-1.95],[-.82,-.3]]);
}

module clip_blank() {
    // A recessed underside keeps the thin drip edge separate from the
    // rounded cable exit. The two rings meet at a self-supporting V.
    rotate_extrude() polygon([
        [0,-7.2],[9.6,-7.2],[9.6,-6.6],[10.2,-6],[10.8,-6.6],
        [10.8,-7.2],[11.8,-7.2],[11.8,-6.2],[11.3,-5.7],
        [11.3,-.5],[10.8,0],[6.16,0],[6.16,1.8],[5.96,2],
        [0,2]]);
}

module clip_arm() {
    // Blind clearance behind this leaf keeps its root closed to the weather.
    // The short shelf catches the inside land, the taper leads on insertion.
    intersection() {
        rotate_extrude() polygon([
            [4.95,-5.5],[6.1,-5.5],[6.1,1.96],[6.4,2.26],
            [snap_r,2.26],[snap_r,2.77],[5.85,4.45],[4.95,4.45]]);
        translate([-2,0,-6]) cube([4,8,11]);
    }
}

module clip_half(od=3.2,slop=.4,play=.22) {
    r=(od+slop)/2;
    assert(od>0 && r<=2.25 && slop>=0 && play>=.12 && play<=.32);
    assert(snap_r>6.4 && snap_r<=7);
    difference() {
        union() {
            difference() {
                intersection() {
                    clip_blank();
                    translate([-13,.05,-8]) cube([26,13,11]);
                }
                translate([-2.6,3.5,-5.2]) cube([5.2,4.3,9]);
            }
            clip_arm();
            clip_key();
        }
        rotate([0,0,180]) clip_key(play);
        // Closed service pocket. In a pinch, open just the remaining
        // 0.8 mm web to reach the outside of the leaf. Discard after use.
        translate([-1.7,5.95,-7.3]) cube([3.4,2.1,1.3]);
        // Bell mouth, straight loose guide, then sealant cup on the dry side.
        rotate_extrude() polygon([[0,-8],[r+.85,-8],[r+.85,-7.2],
            [r+.15,-6.5],[r,-6.1],[r,-1],[2.6,-.2],[2.6,1.65],
            [2.9,2],[2.9,3],[0,3]]);
    }
}

module clip_coupon() {
    // Same 2.4 floor, 25 inside relief, 2 land and 12.8 bore as floor_entry.
    difference() {
        linear_extrude(2.4) offset(r=3) square([30,30],center=true);
        translate([0,0,2]) cylinder(d=25,h=1,$fn=64);
        translate([0,0,-.1]) cylinder(d=12.8,h=3);
    }
}

module clip_seated(od=3.2,slop=.4,play=.22,spread=0) {
    for (a=[0,180]) color(a==0?"Teal":"SlateGray")
        rotate([0,0,a]) translate([0,spread,0]) clip_half(od,slop,play);
}

if (part=="half") translate([0,0,7.2]) clip_half(jacket,jacket_slop,key_slop);
else if (part=="coupon") clip_coupon();
else if (part=="pair") translate([0,0,7.2]) clip_seated(jacket,jacket_slop,key_slop,5);
else if (part=="assembly" || part=="exploded") {
    color("Ivory",.5) clip_coupon();
    translate([0,0,part=="assembly"?0:-12])
        clip_seated(jacket,jacket_slop,key_slop,part=="assembly"?0:6);
    color("DarkOrange") translate([0,0,-24]) cylinder(d=jacket,h=38);
}
