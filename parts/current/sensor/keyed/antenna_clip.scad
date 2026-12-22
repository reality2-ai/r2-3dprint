use <clip_mount.scad>
// Removable antenna brace for the tall clipped solar sides. Print flat.
// X points away from the bridge, +Y toward the open jaws. Dimensions in mm.
// Measure both diameters at the grip, 34 mm above the swivel centre.
lora_d = 14;
wifi_d = 14;
jaw = 2.5;
whip_y = 77.55 + 40; // flush antenna face to swivel axis
$fn = 64;

module cradle(d) {
    // Rounded leads cam the whip through a throat 1.9 mm below nominal.
    r = (d+.3+jaw)/2;
    tip = (d-1.9+jaw)/2;
    a = acos(tip/r);
    assert(d>=11 && d<=16,"Recheck arm and mount clearances outside 11 to 16 mm");
    for (s=[-1,1]) scale([s,1]) {
        for (i=[0:39]) hull()
            for (j=[i,i+1]) let(t=-90+(90+a)*j/40)
                translate([r*cos(t),r*sin(t)]) circle(d=jaw);
        hull() {
            translate([tip,r*sin(a)]) circle(d=jaw);
            translate([tip+1.55,r*sin(a)+2.2]) circle(d=jaw);
        }
    }
    // Join the crown to the common crossbar without shortening the jaws.
    hull() {
        translate([-4,-11.8]) square([8,1.5]);
        translate([0,-r]) circle(d=jaw);
    }
}

clip_mount(snug=true) {
    translate([20,whip_y]) cradle(lora_d);
    translate([-12.25,whip_y]) cradle(wifi_d);
}
