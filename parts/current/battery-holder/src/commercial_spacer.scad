// Commercial 40 x 75 x 20 mm holder: plain spacer for marking actual screw holes.
// Mount flat. Dimensions in mm; no assumed screw spacing or underside projections.
length = 60;
width = 34;
height = 5;
corner_r = 2;
$fn = 64;

assert(height > 0 && corner_r > 0);
assert(min(length,width) > 2*corner_r);
linear_extrude(height=height)
    hull()
        for (x=[-length/2+corner_r,length/2-corner_r],
             y=[-width/2+corner_r,width/2-corner_r])
            translate([x,y]) circle(r=corner_r);
