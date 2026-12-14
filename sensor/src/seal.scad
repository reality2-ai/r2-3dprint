// Rounded rectangular face seal inside the fasteners. All offsets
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

// The compact corner clamps clear the walls and the sliding solar shoes.
// All eight screws sit inside the continuous rounded outline.
corner_clamp = [54.25,76.25];
module clamps() {
    if (compact) four(corner_clamp) children();
    for (a=[0,180]) rotate([0,0,a]) {
        translate([57,0,0]) children();
        translate([0,81.5,0]) rotate([0,0,90]) children();
    }
}

// M3 x 10 from underneath. The shank clears a 3 mm web, crosses
// the 0.3 mm gap and engages the blind lid pilot for 6.7 mm.
clamp_drop = 5.7;
head_seat = height-9;
module clamp_cut() {
    translate([0,0,height-6]) cylinder(d=6.8,h=6+eps);
    translate([0,0,head_seat-eps]) cylinder(d=3.6,h=4);
    // Two short bridges step from the head recess into the smaller bore.
    translate([0,0,head_seat-21]) cylinder(d=6.6,h=21);
    intersection() {
        translate([0,0,head_seat-eps]) cylinder(d=6.6,h=.2+eps);
        block(-4,4,-1.8,1.8,head_seat-eps,head_seat+.2);
    }
    block(-1.8,1.8,-1.8,1.8,head_seat-eps,head_seat+.4);
}

module lid_pilot() {
    translate([0,0,-clamp_drop]) rotate([180,0,0]) blind_pilot(0,clamp_pilot);
}

module clamp_screw() {
    color("SlateGray") translate([0,0,head_seat]) {
        difference() {
            translate([0,0,-3]) cylinder(d=5.5,h=3);
            translate([0,0,-3-eps]) cylinder(d=2.5/cos(30),h=1.5+eps,$fn=6);
        }
        cylinder(d=3,h=3.3);
        translate([0,0,3.3]) cylinder(d=2.6,h=6.7);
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

// Both versions use the same footprint on the print bed.
rim_size = [122,171];
// Slightly fuller corners keep material around the relocated sockets.
rim_radius = compact ? 16.8 : 17.5;
flare_z = height - 16.4; // flare starts above collars and clears the Ø24 plug
flare_top = height-8.6;
assert(flare_top-flare_z >= max((rim_size-body)/2)+(height-flare_z)*draft);
assert(lid_t+clamp_drop-clamp_pilot >= 1.3);
if (compact) {
    // Keep the head recess clear of the drafted wall below the flare.
    assert(norm(corner_clamp-(body/2-[corner,corner]))-3.3 >
           corner-(height-flare_z)*draft);
    assert(rim_radius-norm(corner_clamp-(rim_size/2-[rim_radius,rim_radius])) >= 3.4+.8);
}

module outline(extra=0) {
    offset(r=rim_radius+extra) square(rim_size-[2*rim_radius,2*rim_radius],center=true);
}

module seal_path(delta) {
    offset(r=seal_r+delta) square(2*seal_xy,center=true);
}

module seal_rim() {
    // Grow both sides of the flange from the wall. The inner opening
    // shrinks along the normal of the seal path, including at the bends.
    ledge = height-rim_depth;
    run = 13;  // large enough to start inside the wall even on the diagonals
    difference() {
        union() {
            hull() {
                inset = (height-flare_z)*draft + eps;
                translate([0,0,flare_z]) rounded(body-[2*inset,2*inset],corner-inset,eps);
                translate([0,0,flare_top-eps]) linear_extrude(eps) outline();
            }
            translate([0,0,flare_top-eps]) linear_extrude(height-flare_top+eps) outline();
        }
        // Stop the cutter inside the existing wall. Otherwise the two
        // slopes meet outside the wall and form a detached ring in print.
        intersection() {
            translate([0,0,flare_z-1])
                rounded(body-[wall,wall],corner-wall/2,height-flare_z+2);
            hull() {
                translate([0,0,ledge-run-eps]) linear_extrude(eps) seal_path(run-rim_inset);
                translate([0,0,ledge]) linear_extrude(eps) seal_path(-rim_inset);
            }
        }
        translate([0,0,ledge]) linear_extrude(rim_depth+eps) seal_path(-rim_inset);
    }
}

// Widen the 0.5 mm skirt gap to 2 mm locally. Each vertical flute
// opens below the skirt, clear of the gasket, slide sockets and tracks.
module skirt_drains() {
    for (xy=[[rim_size.x/2+1.5,61],[23,rim_size.y/2+1.5]])
        four(xy) translate([0,0,flare_z]) cylinder(r=3,h=height-flare_z+eps);
}

module runnel() {
    translate([0,0,height-groove_d]) linear_extrude(groove_d+eps) difference() {
        seal_path(groove_w/2);
        seal_path(-groove_w/2);
    }
}

module lid_blank() {
    // Flat underside contacts both rim lands, limiting tube compression.
    clamps() translate([0,0,-clamp_drop]) cylinder(d=6.2,h=clamp_drop+eps);
    if (compact) compact_cap();
    else {
        linear_extrude(lid_t) outline(skirt_gap+skirt_wall);
        translate([0,0,-skirt_depth]) linear_extrude(skirt_depth+eps) difference() {
            outline(skirt_gap+skirt_wall);
            outline(skirt_gap);
        }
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
