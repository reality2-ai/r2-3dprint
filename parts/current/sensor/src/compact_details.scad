// Finish the compact parts without rounding any gasket or fitting surfaces.
// Optional H2S print variant. Keep the A1 mini meshes and mating faces unchanged.
asa_webs = false;
// Start the blend at the top of the keeper eyes. Starting lower leaves
// a tapered crevice between each eye and the rounded track wall.
keeper_height = 24;
module track_blank() {
    top = track_seat+track_roof;
    module plan() {
        hull() {
            for (s=[-1,1]) translate([-66,s*(track_width/2-3)]) circle(r=3);
            translate([-66,-track_width/2]) square([14,track_width]);
        }
    }
    hull() {
        block(-69,-52,-track_width/2,track_width/2,0,keeper_height);
        translate([0,0,keeper_height]) linear_extrude(top-keeper_height) plan();
    }
}

// Spread the load at both vertical joints. The radii run down to the bed.
module track_roots() {
    for (s=[-1,1]) scale([1,s,1]) translate([0,track_width/2,0])
        linear_extrude(track_seat+track_roof) difference() {
            translate([-59,0]) square([7,6]);
            translate([-59,6]) circle(r=6);
        }
}

module keeper_eye() {
    // Rounded tip, solid throat, flat bed. Leave the shackle sweep open.
    rotate([90,0,0]) linear_extrude(14,center=true)
        hull() {
            translate([-83,10]) circle(r=8);
            translate([-83,8]) circle(r=8);
            translate([-69,0]) square([17.2,keeper_height]);
        }
}

module compact_cap() {
    // The logo face prints on the bed. Both bevels grow at 45 degrees.
    bevel = 1.1;
    outer = skirt_gap+skirt_wall;
    hull() {
        translate([0,0,lid_t-eps]) linear_extrude(eps) outline(outer-bevel);
        translate([0,0,lid_t-bevel-eps]) linear_extrude(eps) outline(outer);
        linear_extrude(eps) outline(outer);
    }
    difference() {
        hull() {
            translate([0,0,-skirt_depth]) linear_extrude(eps) outline(outer-.55);
            translate([0,0,-skirt_depth+.55]) linear_extrude(skirt_depth-.55+eps) outline(outer);
        }
        translate([0,0,-skirt_depth-eps]) linear_extrude(skirt_depth+2*eps) outline(skirt_gap);
    }
}

// Print on the broad side. The openings have continuous radii at the webs.
// Keep the full bearing strip between the panel bolts, inside both drivers.
module compact_beam_blank() {
    foot = height+lid_t;
    // The 13.5 mm blind pilot starts on the 6 mm head. Leave 2 mm
    // behind the tapped end instead of 0.5 mm in the original spacer.
    web = asa_webs ? 9.5 : 8;
    function line_z(x,depth=0) = panel_z-x*tan(tilt)-depth/cos(tilt);
    module radiused(r) { offset(r=r) offset(delta=-r) children(); }
    rotate([90,0,0]) linear_extrude(2*riser_half,center=true,convexity=8)
        difference() {
            union() {
                radiused(2) translate([-53,foot]) square([106,6]);
                radiused(2) polygon([[-41.5,foot+1],[41.5,foot+1],
                    [41.5,line_z(41.5)],[-41.5,line_z(-41.5)]]);
            }
            for (s=[-1,1]) {
                a = s*4.5;
                b = s*31.5;
                radiused(4) polygon([[a,foot+6],[b,foot+6],[b,line_z(b,web)],[a,line_z(a,web)]]);
            }
        }
}
