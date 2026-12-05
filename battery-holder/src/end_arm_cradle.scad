// Two-cell clip for the longer protected 18650s (69 mm including cap), with
// copper-tape end contacts carried on side arms.
// User: soldering directly to the cells failed (the terminals will not take
// solder), so end walls return. They must not come up from the bottom: the
// cells overhang the allotted space and only fit above the electronics there.
// The 60 x 43.4 mm foot of the open-ended clip is unchanged. Front, back and
// centre arms leave the clip ends beside the cells and carry an end bar across
// both cell ends. Beyond the foot, everything stays above the cell bottoms
// (3.2 mm), below the cell tops and within the 43.4 mm width.
// Narrow copper tape: one horizontal strip per end, across both terminal
// centres, joins the cells in parallel. It passes through notches between the
// bar and the centre and left arms, and leaves the left side (+Y, viewed from
// above with the minus end down) for soldering the wires away from the cells.
// Rounded dimples (bumps) behind the tape meet each flat negative terminal.
// Diameter remains the previous 18 mm assumption; tape thickness is unmeasured.
part = "assembly"; // tray, empty, assembly, section and build probes
occupied_cells = 2;
probe_cell = -1; // build probes: -1 checks every lane, otherwise one lane index
cell_d = 18;
cell_fit_l = 69; // protected cell, including cap
preload = 0.4; // total, shared by the ends, as the protected single holder
tape_t = 0.1; // illustrative only
tape_w = 4; // preview only: the user's narrow tape width is unmeasured
tape_slot_h = 5; // notch height above the arm undersides: tape up to ~4.5 mm wide
tape_slot_d = 0.6; // notch depth from the bar's inner face: tape plus clearance
mount_lift = 1.4;
floor_t = 1.8;
foot_l = 60; // unchanged open-clip foot; the cells overhang both ends
clip_inset = 0;
thermistor_slot = true;
thermistor_slot_w = 3;
thermistor_slot_depth = 2;
shell_t = 1.6;
radial_clearance = 0.05;
rib_w = 24;
lip_angle = 25;
tip_round = 0.3;
between_shells = 0.8;
end_t = 1; // end bar thickness along the cells
bar_below = 4; // end bar reaches this far below the cell axis, where supported
bar_above = 6; // and this far above it: still 3 mm below the cell tops
arm_clearance = 0.3; // from the cell surface at its widest
arm_embed = 2; // arms run this far into the clip ends
arm_edge_inset = 0.02; // keeps outer arm faces off the shells' tangent line
arm_lift = 0.05; // undersides meet the foot just above its top edge, not on it
centre_arm = true; // supports the end bar between the two lanes
dimple_h = 1; // negative-terminal bumps behind the tape
dimple_d = 5;
mark_h = 0.4; // raised polarity marks on top of the centre arms
mark_size = 3;
mark_stroke = 0.6;
mark_offset = 2.5; // mark centre inboard of the end bar's inner face
$fn = 128;

cells = 2;
inside_r = cell_d/2+radial_clearance;
outside_r = inside_r+shell_t;
pitch = 2*outside_r+between_shells;
base_w = 2*outside_r+(cells-1)*pitch;
cell_z = floor_t+cell_d/2; // above the deck underside
deck_top = mount_lift+floor_t; // cell bottoms
axis_z = deck_top+cell_d/2;
function cy(i) = outside_r+i*pitch;
mid_y = (cy(0)+cy(1))/2;
stations = [clip_inset+rib_w/2,foot_l-clip_inset-rib_w/2];
thermistor_slot_x = foot_l/2;
thermistor_slot_l = cy(0);
thermistor_floor_t = deck_top-thermistor_slot_depth;
// Relaxed taped contact surfaces, centred on the foot.
gap = cell_fit_l-preload;
neg_plane = foot_l/2-gap/2; // tape surface over the dimple tops
pos_plane = foot_l/2+gap/2;
neg_face = neg_plane-tape_t-dimple_h; // flat plastic inner faces of the end bars
pos_face = pos_plane+tape_t;
neg_out = neg_face-end_t;
pos_out = pos_face+end_t;
cell_start = foot_l/2-cell_fit_l/2;
cell_end = cell_start+cell_fit_l;
bar_top = axis_z+bar_above;
arm_top = bar_top-end_t/2; // arms stop where the bar's rounded top begins
function reach(positive) = positive ? pos_out-foot_l : -neg_out; // bar beyond the foot
// Flat bar underside bridges between arms; never below the arms' 45-degree undersides.
function bar_bottom(positive) = max(axis_z-bar_below, deck_top+reach(positive));
arm_ys = concat(
    [[arm_edge_inset,cy(0)-cell_d/2-arm_clearance],
     [cy(cells-1)+cell_d/2+arm_clearance,base_w-arm_edge_inset]],
    centre_arm ? [[cy(0)+cell_d/2+arm_clearance,cy(1)-cell_d/2-arm_clearance]] : []);
assert(occupied_cells>=0 && occupied_cells<=cells && probe_cell<cells);
assert(stations[1]-stations[0]>rib_w, "Leave a central access gap");
assert(reach(false)>0 && reach(true)>0, "End bars must sit beyond the foot");
assert(min([for(a=arm_ys) a[1]-a[0]])>=1.2, "Arms need at least three 0.4 mm lines");
assert(bar_top<axis_z+cell_d/2, "Stay below the cell tops: no added height");
assert(axis_z-dimple_d/2>=bar_bottom(false), "Dimples must stay on the bar");
assert(!centre_arm || mark_size<=arm_ys[2][1]-arm_ys[2][0]-0.4);
assert(mark_stroke>=0.45 && end_t+mark_offset+mark_size/2<=reach(true));
assert(centre_arm, "The centre arm also carries the tape notch");
assert(tape_slot_d>=0.45 && end_t+tape_slot_d<end_t+mark_offset-mark_size/2);
assert(axis_z+tape_slot_h/2<=arm_top-2, "Keep at least 2 mm joining arms to the bar");
assert(!thermistor_slot || thermistor_floor_t>=1.2-0.000001,
       "Keep at least 1.2 mm beneath the thermistor");
assert(!thermistor_slot ||
       (thermistor_slot_x-thermistor_slot_w/2>stations[0]+rib_w/2 &&
        thermistor_slot_x+thermistor_slot_w/2<stations[1]-rib_w/2),
       "Keep the slot between the curved retaining sections");

module section_profile() {
    offset(r=tip_round) offset(delta=-tip_round)
        polygon(concat(
            [for(a=[180-lip_angle:1:360+lip_angle])
                [outside_r*cos(a),cell_z+outside_r*sin(a)]],
            [for(a=[360+lip_angle:-1:180-lip_angle])
                [inside_r*cos(a),cell_z+inside_r*sin(a)]]));
}

module thermistor_groove(inset=0) {
    // Battery-facing groove, entering from the -Y (Y=0) edge under the first lane.
    translate([thermistor_slot_x-thermistor_slot_w/2+inset,
               -0.01,thermistor_floor_t+inset])
        cube([thermistor_slot_w-2*inset,thermistor_slot_l+0.01-inset,
              thermistor_slot_depth+0.01-2*inset]);
}

module rounded_cap(d,h) {
    r = (pow(d/2,2)+pow(h,2))/(2*h);
    rotate([0,90,0]) rotate_extrude($fn=96) polygon(concat(
        [[0,-0.1],[d/2,-0.1]],
        [for(j=[0:24]) let(rad=d/2*(1-j/24))
            [rad,h-r+sqrt(r*r-rad*rad)]]));
}

module clip_body() {
    cube([foot_l,base_w,deck_top]);
    translate([0,0,mount_lift])
        for(i=[0:cells-1]) for(x=stations)
            translate([x-rib_w/2,cy(i),0]) rotate([90,0,90])
                linear_extrude(rib_w) section_profile();
}

// One end, in local x: outer face at 0, increasing towards the cells.
module end_structure(positive=false) {
    d = reach(positive);
    bb = bar_bottom(positive);
    // Full-width bar with a fully rounded top, so tape can wrap over it.
    translate([0,base_w,0]) rotate([90,0,0]) linear_extrude(base_w)
        polygon(concat([[0,bb],[end_t,bb]],
            [for(a=[0:180/16:180]) [end_t/2*(1+cos(a)),arm_top+end_t/2*sin(a)]]));
    if(!positive) for(i=[0:cells-1])
        translate([end_t,cy(i),axis_z]) rounded_cap(dimple_d,dimple_h);
    // Arms beside the cells, with 45-degree undersides rising from the foot edge.
    // The centre and left arms have open-bottomed tape notches beside the bar.
    difference() {
        for(a=arm_ys) translate([0,a[1],0]) rotate([90,0,0])
            linear_extrude(a[1]-a[0]) polygon([
                [0,deck_top+d+arm_lift],[d+arm_embed,deck_top-arm_embed+arm_lift],
                [d+arm_embed,arm_top],[0,arm_top]]);
        for(a=[arm_ys[1],arm_ys[2]])
            translate([end_t,a[0]-0.01,-1])
                cube([tape_slot_d,a[1]-a[0]+0.02,axis_z+tape_slot_h/2+1]);
    }
    // Polarity on top of the centre arm, clear of tape wrapped over the bar.
    if(centre_arm) translate([end_t+mark_offset,mid_y,arm_top-0.1]) {
        translate([-mark_stroke/2,-mark_size/2,0]) cube([mark_stroke,mark_size,mark_h+0.1]);
        if(positive) translate([-mark_size/2,-mark_stroke/2,0])
            cube([mark_size,mark_stroke,mark_h+0.1]);
    }
}

module at_end(positive=false, spread=0) {
    if(positive) translate([pos_out+spread,0,0]) mirror([1,0,0]) children();
    else translate([neg_out-spread,0,0]) children();
}

module cradle(spread=0) {
    difference() {
        union() {
            clip_body();
            for(positive=[false,true]) at_end(positive,spread) end_structure(positive);
        }
        if(thermistor_slot) thermistor_groove();
    }
}

module tape_preview() {
    // Illustrative: one strip per end across both terminal centres (over the
    // dimples at the negative end), out through the notches to the left side.
    for(positive=[false,true]) at_end(positive) {
        translate([end_t,cy(0)-dimple_d,axis_z-tape_w/2])
            cube([tape_t,base_w-cy(0)+dimple_d,tape_w]);
        translate([end_t,base_w,axis_z-tape_w/2]) cube([6,tape_t,tape_w]);
        if(!positive) for(i=[0:cells-1]) intersection() {
            difference() {
                translate([end_t+tape_t,cy(i),axis_z]) rounded_cap(dimple_d,dimple_h);
                translate([end_t,cy(i),axis_z]) rounded_cap(dimple_d,dimple_h);
            }
            translate([0,0,axis_z-tape_w/2]) cube([end_t+dimple_h+1,base_w,tape_w]);
        }
    }
}

module cell(i,lift=0) {
    translate([cell_start,cy(i),axis_z+lift]) rotate([0,90,0])
        cylinder(d=cell_d,h=cell_fit_l);
}

module probe_cells(lift=0) {
    for(i=[0:cells-1]) if(probe_cell<0 || probe_cell==i) cell(i,lift);
}

module preview_cells() {
    if(occupied_cells>0) for(i=[0:occupied_cells-1]) cell(i);
}

module contact_masks() {
    // Only the axial overlaps at the two terminal faces are intentional.
    translate([cell_start-0.001,-1,deck_top-0.001])
        cube([neg_plane-tape_t-cell_start+0.002,base_w+2,cell_d+0.002]);
    translate([pos_face-0.001,-1,deck_top-0.001])
        cube([cell_end-pos_face+0.002,base_w+2,cell_d+0.002]);
}

module below_overhang_limit() {
    // Outside the foot: anything below a 45-degree line rising from the cell
    // bottoms at the foot edge would need support or could reach the electronics.
    for(m=[0,1]) translate([m*foot_l,0,0]) mirror([m,0,0])
        translate([0,base_w+1,0]) rotate([90,0,0]) linear_extrude(base_w+2)
            polygon([[-0.01,-1],[-0.01,deck_top-0.01],[-40,deck_top+40-0.01],[-40,-1]]);
}

if(part=="tray") cradle();
else if(part=="interference") intersection() { cradle(); probe_cells(); }
else if(part=="unexpected-interference") difference() {
    intersection() { cradle(); probe_cells(); }
    contact_masks();
}
else if(part=="relieved-interference") intersection() {
    // Geometric proxy only: move each taped end outward by half the preload.
    // This does not simulate the bar's bend, contact force or fatigue.
    cradle(preload/2+tape_t); probe_cells();
}
else if(part=="retention") intersection() {
    cradle(); probe_cells(0.8);
    // Exclude axial terminal contact: capture must come from the curved lips.
    translate([neg_plane+0.01,-1,-1]) cube([pos_face-neg_plane-0.02,base_w+2,40]);
}
else if(part=="footprint") intersection() {
    cradle(); translate([-50,-1,0]) cube([foot_l+100,base_w+2,0.01]);
}
else if(part=="unsupported") intersection() { cradle(); below_overhang_limit(); }
else if(part=="thermistor-clearance") intersection() { cradle(); thermistor_groove(0.01); }
else if(part=="section") {
    color("SteelBlue") render() intersection() {
        cradle(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
    color([0.72,0.38,0.18]) intersection() {
        tape_preview(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
    color([0.3,0.32,0.35]) intersection() {
        preview_cells(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
}
else {
    color("SteelBlue") render() cradle();
    color([0.72,0.38,0.18]) tape_preview();
    if(part=="assembly") color([0.3,0.32,0.35]) preview_cells();
}
