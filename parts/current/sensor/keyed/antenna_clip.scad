// Both pivots 37 mm from the flush wall. Bed face goes up in service.
$fn=64;
jaw=2.5;
whip_y=77.55+37;

module cradle(d, capture=1.9) {
    // Rounded leads cam the whip through a throat capture mm below nominal.
    r = (d+.3+jaw)/2;
    tip = (d-capture+jaw)/2;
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

module half() {
    // Outside bearing, seated against Y=99. The legs are 10 mm deep.
    polygon([[18.7,106.8],[18.7,100.1],[19.6,99],[25.5,99],
             [26.5,100.2],[26.5,107.5],[24.5,109.5],[17,109.5]]);
    // Post inside corner X=17, Y=89. The lead-in ends in a long flat.
    // Slope the back 0.12 mm toward the post at the outside corner.
    // The little ramp at the root takes up clearance after insertion.
    polygon([[12.1,106.4],[13.45,104.5],[13.45,85.3],[14.15,84.6],
             [16.1,84.6],[19.05,87.6],[19.05,89.00],[17.64,88.88],
             [16.95,89.26],[16.86,104.5],[17.7,105.8],[17.7,107.1]]);
}

// Carry each side of the curve into the crossbar. The extra width fades
// before the mouth so the final part of each arm can still spring open.
module shoulder(x,y) {
    for (side=[-1,1]) translate([x,y]) scale([side,1])
        hull() {
            translate([6.5,107.85-y]) circle(r=2);
            translate([7.85,-4.2]) circle(r=2.1);
            translate([8.15,-1.9]) circle(r=1.65);
            translate([8.35,.2]) circle(r=1.25);
            translate([2,107.85-y]) circle(r=1.9);
        }
}

module mount() {
    mirror([1,0,0]) difference() {
        linear_extrude(5.6) offset(r=-.32) offset(r=.32) union() {
            translate([-22,105.8]) square([44,3.7]);
            for (s=[-1,1]) scale([s,1]) half();
            children();
        }
        // Keep both hooks at 4.6 in the 5 mm window. On the brace only,
        // build up the crossbar and jaw roots beyond the posts, returning
        // to 4 mm at the tips. The bed face remains completely flat.
        translate([-55,0,0]) rotate([90,0,90]) linear_extrude(110)
            polygon(concat([[82,3.2],[88.2,3.2],[89.6,4.6]],
                [[102,4.6],[105,5.6],[112.5,5.6],[117.5,4]],
                [[135,4],[135,7],[82,7]]));
    }
}

// Tie each fork into its bearing block to 0.25 mm from the post face.
// The free length from the post face to the hook is 14.4 mm.
module root_link() {
    for (s=[-1,1]) scale([s,1])
        translate([16,99.25]) square([5,7.35]);
}

// Link the outer shoulders to the bearing blocks without filling the slots.
module jaw_link(x, side) {
    hull() {
        translate([24.6*side,103.3]) circle(r=1.9);
        translate([x+7.85*side,whip_y-4.2]) circle(r=2.1);
        translate([22.5*side,106.2]) circle(r=1.5);
    }
}

difference() {
    mount() {
        root_link();
        // The Wi-Fi bore leaves only 1.6 mm behind the jaw. Extend
        // the crossbar inwards locally without moving the antenna.
        hull() {
            translate([-12.25,106.8]) circle(r=2);
            translate([-7,106.8]) circle(r=1);
            translate([-15,106.8]) circle(r=2);
        }
        for (x=[20,-12.25]) {
            jaw_link(x,sign(x));
            shoulder(x,whip_y);
            intersection() {
                translate([x,whip_y]) cradle(14,2.4);
                translate([x-12,105.8]) square([24,24]);
            }
        }
    }
    for (x=[20,-12.25])
        translate([-x,whip_y,-1]) cylinder(d=14.3,h=7,$fn=128);
    // Three dots identify the 37 mm reach.
    for (i=[-1:1])
        translate([i*3,107.65,5]) cylinder(d=1.8,h=1);
}
