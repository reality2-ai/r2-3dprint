// Trial through-panel seat. Only the reinforced floor is printed.
// Fit an intact DFRobot SEN0676 from above and fasten it from below.
factory_hole = 49;
land_d = 76;
land_t = 4;
module factory_land() {
    cylinder(d=land_d,h=land_t,$fn=128);
}
module factory_bore() {
    translate([0,0,-1]) cylinder(d=factory_hole,h=land_t+2,$fn=192);
}
module factory_test() {
    difference() {
        factory_land();
        factory_bore();
    }
}

// Assembly envelope only. G1 1/2 thread shown at its crest diameter.
// Assume a 1 mm compressed face seal and an 8 mm thick retaining nut.
module factory_unit() {
    color("DimGray") translate([0,0,land_t]) difference() {
        cylinder(d=52,h=1);
        cylinder(d=49,h=1);
    }
    color("SlateGray") translate([0,0,land_t+1]) {
        cylinder(d=70,h=18.5,$fn=6);
        translate([0,0,18.5]) cylinder(d=52.65,h=8.5);
        translate([0,0,-17]) cylinder(d=47.803,h=17);
        translate([0,0,-17]) resize([36.6,36.6,9.65])
            intersection() {
                sphere(r=1);
                translate([-1,-1,-1]) cube([2,2,1]);
            }
    }
    color("Silver") translate([0,0,-8]) difference() {
        cylinder(d=68,h=8,$fn=6);
        cylinder(d=47.803,h=8);
    }
}
