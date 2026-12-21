// MarikoNode 73 mm lid, 4 mm OD / 2 mm ID silicone tube.
// Trial inserts only. Check compression and leak-test the joint before use.
// The print bed is parallel to the closed lid. Keep the flat faces horizontal.
// Left to right, looking down the print bed, three flats then the round reference.
part = "set"; // [set, flat, round]
width = 2.50; // Custom flat width in mm
length = 12;  // Half goes into each end
height = 1.0; // 3.2 mm closed gap less two nominal 1 mm tube walls leaves 1.2 mm
bevel = 0.30;
lead = 1.6;
$fn = 64;

assert(length > 2*lead && lead > 0);
assert(height > 2*bevel && bevel > 0);

module profile(w,round_ref) {
    if (round_ref) {
        // Nominal 2 mm cylinder with a small bed flat so it prints on its side.
        intersection() {
            translate([0,.7]) circle(d=2);
            translate([-1,0]) square([2,2]);
        }
    } else {
        // Four 45 degree corners. At 2.50 x 1 mm the perimeter is 6.30 mm,
        // close to the 6.28 mm circumference of an unstretched 2 mm bore.
        a = w/2;
        b = bevel;
        assert(a > b);
        polygon([[-a+b,0],[a-b,0],[a,b],[a,height-b],
                 [a-b,height],[-a+b,height],[-a,height-b],[-a,b]]);
    }
}

module joiner(w,round_ref=false) {
    // Both tapered tips touch the bed. No centre collar between the cut ends.
    hull() for(s=[-1,1],tip=[0,1])
        translate([0,s*(length/2-.01-(tip ? 0 : lead)),0])
        rotate([90,0,0]) linear_extrude(.02,center=true)
        scale(tip ? [.60,.70] : [1,1]) profile(w,round_ref);
}

if (part=="set") {
    for (i=[0:2]) translate([8*i-12,0,0]) joiner([2.35,2.50,2.65][i]);
    translate([12,0,0]) joiner(2,true);
} else if (part=="round") joiner(2,true);
else if (part=="flat") joiner(width);
else assert(false,"Select set, flat or round");
