// Rounded rectangular face seal inside the four clamps and four solar mounts. All offsets
// use the same arc centres, so the groove width stays constant around corners.
seal_xy = [25,49];
seal_r = 25;
tube_od = 4;
tube_id = 2;
groove_w = 5.4;
groove_d = 3.2;
rim_depth = 4.3;
rim_inset = 3.7;
skirt_depth = 6;
skirt_gap = .5;
skirt_wall = 2;
tongue_gap = .5;
tongue_wall = 1.6;
clamp_pilot = 7.5;
tube_length = 4*(seal_xy.x+seal_xy.y) + 2*PI*seal_r;
assert(rim_depth-groove_d>=1 && rim_inset-groove_w/2>=1);
assert(tube_od>groove_d && groove_d>tube_od-tube_id);

// One dedicated clamp at each edge midpoint. Rotate the local X axis outwards.
// Short bosses clear the old metal rail tops at Z=66.
module clamps() {
    for (a=[0,180]) rotate([0,0,a]) {
        translate([56.5,0,0]) children();
        translate([0,81,0]) rotate([0,0,90]) children();
    }
}

// M3 reference geometry. The pilot receives the simplified thread root.
// The additional 6 mm under the solar screw head passes through the foot.
module cap_screw(foot=0) {
    top = height+lid_t+foot;
    color("SlateGray") {
        translate([0,0,top-10-foot]) cylinder(d=2.6,h=6.8);
        translate([0,0,height]) cylinder(d=3,h=lid_t+foot);
        translate([0,0,top]) difference() {
            cylinder(d=5.5,h=3);
            translate([0,0,1.5]) cylinder(d=2.5/cos(30),h=2,$fn=6);
        }
    }
}

module ears() {
    clamps() hull() {
        circle(r=4.5);
        translate([-4.5,0]) square([1,15],center=true);
    }
}

module outline(extra=0) {
    offset(r=extra) union() {
        offset(r=corner) square(body-[2*corner,2*corner],center=true);
        ears();
    }
}

module seal_path(delta) {
    offset(r=seal_r+delta) square(2*seal_xy,center=true);
}

module seal_rim() {
    // Support the groove through all four corners, including between posts.
    translate([0,0,height-rim_depth]) linear_extrude(rim_depth) difference() {
        offset(r=corner-.2) square(body-[2*corner,2*corner],center=true);
        seal_path(-rim_inset);
    }
    translate([0,0,height-9]) linear_extrude(9) ears();
}

module runnel() {
    translate([0,0,height-groove_d]) linear_extrude(groove_d+eps) difference() {
        seal_path(groove_w/2);
        seal_path(-groove_w/2);
    }
}

module lid_blank() {
    // Flat underside contacts both rim lands, limiting tube compression.
    linear_extrude(lid_t) outline(skirt_gap+skirt_wall);
    translate([0,0,-skirt_depth]) linear_extrude(skirt_depth+eps) difference() {
        outline(skirt_gap+skirt_wall);
        outline(skirt_gap);
    }
    translate([0,0,-3]) linear_extrude(3+eps) difference() {
        seal_path(-rim_inset-tongue_gap);
        seal_path(-rim_inset-tongue_gap-tongue_wall);
    }
}

// Hollow tube reference. A stadium section preserves wall area and perimeter
// when closed. This is an inspection envelope, not a prediction of deformation.
module gasket(closed=false) {
    h = closed ? groove_d : tube_od;
    flat = PI*(tube_od-h)/2;
    steps = 16;
    path = [for (c=[0:3], i=[0:steps])
        let(a=c*90+i*90/steps)
        [c==0||c==3 ? seal_xy.x : -seal_xy.x, c<2 ? seal_xy.y : -seal_xy.y, a]];
    module sweep(d) {
        r = d/2;
        profile = [for (s=[0:1], j=[0:steps-(closed ? 0 : 1)])
            let(b=-90+s*180+j*180/steps)
            [(s==0 ? flat/2 : -flat/2)+r*cos(b), r*sin(b)]];
        n = len(profile);
        m = len(path);
        polyhedron(
            points=[for(p=path,q=profile)
                [p.x+(seal_r+q.x)*cos(p.z),p.y+(seal_r+q.x)*sin(p.z),h/2+q.y]],
            faces=[for(i=[0:m-1],j=[0:n-1])
                let(k=(i+1)%m,l=(j+1)%n) each [[i*n+j,i*n+l,k*n+l],[i*n+j,k*n+l,k*n+j]]],
            convexity=12);
    }
    difference() {
        sweep(h);
        sweep(h-tube_od+tube_id);
    }
}
