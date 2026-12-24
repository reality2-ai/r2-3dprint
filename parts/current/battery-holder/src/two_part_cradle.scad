// Two-part holder for two or three protected 18650s (69 mm including cap).
// The 60 mm foot carries two recessed catches and a thermistor post. Only the
// foot touches the PCB. The contact frame prints upside down with the roof
// on the bed. Each 2 mm end bar has two open 2.1 mm copper exits.
// Overall frame length is 73.8 mm. The extra material is on the outside.
// Keep 9.6 mm of clearance below the overhanging ends, 1 mm negative
// dimples and 0.4 mm nominal preload with the assumed 0.1 mm copper.
// Solid spring legs run inside the deck outline and hook under the base lugs.
//
// The three-cell version (user request) must be narrow (user: 60 mm, then
// about 2 mm more was spare), so it is "slim": three 18.5 mm lanes (see fit_d)
// leave 1.5 mm at each edge and between neighbours, 61.5 mm in all. The user
// then asked for the same design with two cells (41.5 mm wide); slim=false
// still builds the earlier two-cell design with separate shells. Each cell
// no longer has its own shell. The base is one cradle block per clip section:
// outer walls with 25-degree lips over the outer cells, and dividers between
// cells with small 15-degree lips on both faces (user: shape the dividers to
// hold the cells, but not so much that they will not go in). The dividers
// cannot flex towards a fitted neighbour, so a cell going in pushes the row
// sideways against the outer walls: the divider lips stay much smaller (0.31 mm)
// than the outer ones (0.85 mm). The frame roof also covers every cell's shoulders.
// No centre rails (they would be under 1 mm thick): the roof joins the bars,
// with slots in both side rails. The thermistor bead
// drops into the notch between two cells and their bottoms, on a lower post.
include <usb_ph4.scad>
usb_clip = false; // Optional B12/B14 two-cell base with the right-side PH4 grip
part = "assembly"; // base, frame, frame-print, assembly, exploded, section and build probes
cells = 2; // cells side by side: 2, or 3 (user: three-cell version, at most 60 mm wide)
slim = true; // dividers instead of separate shells (see above); false: earlier two-cell design
slim_gap = 1.5; // slim: cell-to-cell and cell-to-edge (wall + 0.05 clearance)
// Thermistor leads (user: how do the wires reach the bead?): a slot down the
// post's -Y side from the cup, and an open groove in the deck from there to the
// -Y edge, under the cell and the right leg. The user found the first groove,
// at X=30, passed under the snap lug, so the leads had to be threaded through
// and soldered afterwards. The groove now jogs to X=25.5, between the clip
// section and the lug: open from above all the way, so a ready-wired
// thermistor can be pressed in (before the cells).
wire_channel = slim;
wire_w = 1.5;
wire_depth = 1.5; // below the cell bottoms (deck top), leaving 1.7 mm under it
wire_exit_x = 25.5; // groove to the edge here: between clip end (24) and lug (27)
occupied_cells = -1; // preview: -1 fills every lane
thermistor_gap = 0; // bead between cells thermistor_gap and thermistor_gap+1 (0: -Y side)
section_x = 12; // cross-section view only
probe_cell = -1; // build probes: -1 checks every lane, otherwise one lane index
cell_d = 18;
// Slim: the lanes, lips, roof and bead are drawn for fatter cells than 18 mm.
// User: the 60 mm print bowed at the bottom with the cells in, and about 2 mm
// of width was spare. Protected cells are often over 18 mm (the protection
// strip runs down the side), and in one block the excess adds up across the
// row. 18.5 mm lanes use 1.5 mm of the spare width (61.5 mm).
fit_d = slim ? 18.5 : cell_d;
cell_fit_l = 69;
preload = 0.4; // total, shared by the ends
tape_t = 0.1; // illustrative only
tape_w = 6; // user: tape about 5-6 mm wide
tape_bottom_gap = 0.3; // tape starts above the bars' lead-in chamfer
slot_d = 2.1; // open slot between bar and rail, for laying the tape
slot_clear = 0.3; // above the tape's top edge
mount_lift = 1.4;
floor_t = 1.8;
foot_l = 60;
shell_t = slim ? slim_gap-0.05 : 1.6; // slim: outer walls 1.45 mm at the equator
radial_clearance = 0.05;
rib_w = 24;
lip_angle = 25;
divider_lip_angle = 15; // slim dividers: 0.31 mm over each cell (0 = straight dividers)
tip_round = 0.3;
between_shells = 0.8;
end_t = 2; // grow outwards, keep the two contact planes fixed
under_z = 9.6; // nothing beyond the foot is lower (components below)
top_below_cells = 0.5; // frame top this far below the cell tops
fit = 0.2; // frame-to-base clearance
rail_clearance = 0.3; // rails stay this far outside the cells' widest points
chamfer = 0.3; // lead-in on the bars' inner bottom edges
dimple_h = 1;
dimple_d = 5;
thermistor_d = 4; // user: bead about 4 mm
post_w = 2;
post_l = 5;
post_below_axis = 0.8;
lug_x = slim ? [26.8,33.2] : [27,33]; // snap lugs between the clip sections, at both edges
// The keyed pair has no through window. Toe and lug sit inboard of
// the rail so the leg clears the PCB hardware during release.
toe_y = 2.80;
nose_y = 2.20;
toe_top = 4.9;
lug_face = 3.05;
lug_t = 1.85; // legacy separate-shell variant below
lug_top = 6.8;
hook_depth = 0.9; // 0.8 mm of square shoulder behind the leg
hook_bottom = 5.05;
hook_top = 6.65;
window = [26.8,33.2,4.9,7.25]; // leg window x0, x1, z0, z1
leg_chamfer = 0.55;
mark_depth = 0.4; // polarity marks recessed into the frame top
mark_size = 3;
mark_stroke = 0.6;
mark_offset = 3.8; // inboard of the bar's inner face
roof_clearance = 0.4; // roof arcs outside the cells
roof_edge = 0.6; // vertical edge where each arc meets the top, instead of a feather edge
roof_steps = 24;
$fn = 128;

inside_r = fit_d/2+radial_clearance;
outside_r = inside_r+shell_t;
pitch = slim ? fit_d+slim_gap : 2*outside_r+between_shells;
base_w = 2*outside_r+(cells-1)*pitch;
cell_z = floor_t+fit_d/2;
deck_top = mount_lift+floor_t; // cell bottoms
axis_z = deck_top+fit_d/2; // cells rest on the deck
function cy(i) = outside_r+i*pitch;
mid_y = (cy(thermistor_gap)+cy(thermistor_gap+1))/2; // bead, post and marks
stations = [rib_w/2,foot_l-rib_w/2];
clip_ends = [rib_w,foot_l-rib_w]; // facing ends of the two clip sections
lip_top = mount_lift+cell_z+outside_r*sin(lip_angle);
frame_top = deck_top+cell_d-top_below_cells; // below even an 18 mm cell's top
rail_z = lip_top+fit; // rail undersides over the clip sections
thermistor_x = foot_l/2;
// Bead 0.05 mm from both neighbouring cells: at axis height when the cells are
// 4.1 mm apart, lower (towards the cell bottoms) when they are closer.
bead_drop = let(d2=pow(fit_d/2+thermistor_d/2+0.05,2)-pow(pitch/2,2)) d2>1e-9 ? sqrt(d2) : 0;
bead_z = axis_z-bead_drop;
post_top = bead_z-post_below_axis;
cone_apex = bead_z-thermistor_d/2*sqrt(2);
mid_rail_z = bead_z+thermistor_d/2+fit; // centre rail underside over the bead
gap = cell_fit_l-preload;
neg_plane = foot_l/2-gap/2;
pos_plane = foot_l/2+gap/2;
neg_face = neg_plane-tape_t-dimple_h;
pos_face = pos_plane+tape_t;
neg_out = neg_face-end_t;
pos_out = pos_face+end_t;
cell_start = foot_l/2-cell_fit_l/2;
cell_end = cell_start+cell_fit_l;
tape_z = under_z+chamfer+tape_bottom_gap; // tape band bottom
slot_top = tape_z+tape_w+slot_clear;
centre_rails = pitch-fit_d-2*rail_clearance>=1.2;
rail_ys = concat([[0,cy(0)-fit_d/2-rail_clearance]], // right, solid to the bar
           centre_rails ? [for(i=[0:cells-2])
               [cy(i)+fit_d/2+rail_clearance,cy(i+1)-fit_d/2-rail_clearance]] : [],
           [[cy(cells-1)+fit_d/2+rail_clearance,base_w]]); // left, tape exit
n_rails = len(rail_ys);
filled = occupied_cells<0 ? cells : occupied_cells;
leg_x = [clip_ends[0]+fit,clip_ends[1]-fit];
// Two stops on the tape-exit edge catch the longer, opposite leg on reversal.
key_length = 1.4;
key_top = lip_top-0.4;
keyed_leg_x = [leg_x[0]+key_length,leg_x[1]-key_length];
roof_edge_z = frame_top-roof_edge;
assert(cells>=2 && filled<=cells && probe_cell<cells);
assert(divider_lip_angle>=0 && divider_lip_angle<lip_angle, "Divider lips smaller than the outer lips");
assert(thermistor_gap>=0 && thermistor_gap<=cells-2);
assert(min([for(a=rail_ys) a[1]-a[0]])>=1.2-1e-9, "Rails need at least three 0.4 mm lines");
assert(frame_top<deck_top+cell_d, "Stay below the cell tops");
assert(rail_z<frame_top-3, "Keep the rails over the clips at least 3 mm deep");
assert(frame_top-slot_top>=4, "Keep at least 4 mm joining the rails to each bar");
assert(axis_z-dimple_d/2>=under_z && tape_z<axis_z-1.5);
assert(slot_d>=1.2 && mark_offset-mark_size/2>slot_d);
assert(roof_clearance>=rail_clearance && roof_edge>=0.45 && roof_edge_z>rail_z+1);
assert(cy(0)-roof_w(rail_z)>rail_ys[0][1] && (!centre_rails || cy(0)+roof_w(rail_z)<rail_ys[1][0]),
       "Roof must cover the rails it joins");
assert(!slim || cy(1)-cy(0)-2*roof_w(rail_z)>=1.2, "Roof between cells too thin");
assert(slim || window[0]<lug_x[0]-0.1 && window[1]>lug_x[1]+0.1 &&
       window[2]<hook_bottom && window[3]>hook_top);
assert(lug_x[0]>leg_x[0] && lug_x[1]<leg_x[1]);
assert(!slim || (toe_top < hook_bottom && toe_y < lug_face && toe_y > nose_y));
assert(thermistor_x-post_l/2>clip_ends[0] && thermistor_x+post_l/2<clip_ends[1]);
assert(post_top<bead_z && post_top>bead_z-thermistor_d/2/sqrt(2)+0.2);
assert(cone_apex>deck_top+0.6, "Keep a floor under the bead cup");
assert(!wire_channel || (deck_top-wire_depth>=1.2 && wire_w<post_l-2
       && wire_exit_x-wire_w/2>=clip_ends[0]+0.5 && wire_exit_x+wire_w/2<=lug_x[0]-0.5),
       "Wire channel: open from above, clear of the clip section and the lug");

module section_profile() {
    offset(r=tip_round) offset(delta=-tip_round)
        polygon(concat(
            [for(a=[180-lip_angle:1:360+lip_angle])
                [outside_r*cos(a),cell_z+outside_r*sin(a)]],
            [for(a=[360+lip_angle:-1:180-lip_angle])
                [inside_r*cos(a),cell_z+inside_r*sin(a)]]));
}

// Slim: one cradle block per clip section, across all cells (YZ, global coordinates).
module slim_profile() {
    offset(r=tip_round) offset(delta=-tip_round) difference() {
        translate([0,mount_lift]) square([base_w,lip_top-mount_lift]);
        for(i=[0:cells-1]) let(d=inside_r*cos(divider_lip_angle),
                               l=i==0 ? inside_r*cos(lip_angle) : d,
                               r=i==cells-1 ? inside_r*cos(lip_angle) : d) {
            translate([cy(i),axis_z]) circle(r=inside_r);
            translate([cy(i)-l,axis_z]) square([l+r,lip_top]); // vertical above each lip
        }
    }
}

module rounded_cap(d,h) {
    r = (pow(d/2,2)+pow(h,2))/(2*h);
    // On a smaller slim cell the dimple meets the lead-in chamfer. Bury its
    // cylindrical root behind that face so the tangent point cannot leave a sliver.
    embed = slim && axis_z-d/2 < under_z+chamfer ? chamfer+0.1 : 0.1;
    rotate([0,90,0]) rotate_extrude($fn=96) polygon(concat(
        [[0,-embed],[d/2,-embed]],
        [for(j=[0:24]) let(rad=d/2*(1-j/24))
            [rad,h-r+sqrt(r*r-rad*rad)]]));
}

// ---------- Part 1: base ----------
module thermistor_post() {
    difference() {
        translate([thermistor_x-post_l/2,mid_y-post_w/2,deck_top-0.01])
            cube([post_l,post_w,post_top-deck_top+0.01]);
        translate([thermistor_x,mid_y,cone_apex])
            cylinder(r1=0,r2=thermistor_d,h=thermistor_d,$fn=64);
    }
}

module lug() {
    if(slim) {
        // The back slopes under the cell shoulder. Widen the stem into the
        // deck, clear of the open thermistor groove on the entry side.
        prism_x([[lug_face,deck_top-.1],[6.3,deck_top-.1],
                 [4.85,4.75],[3.5,6.4],[3.1,6.4],[nose_y,5.5],
                 [nose_y,hook_bottom],[lug_face,hook_bottom]],lug_x[0],lug_x[1]);
    } else shell_lug();
}

module shell_lug() {
    // Right-hand (-Y) lug; the hook faces the frame leg outside it.
    face = rail_ys[0][1]+0.1;
    translate([lug_x[0],face,deck_top-0.01])
        cube([lug_x[1]-lug_x[0],lug_t,lug_top-deck_top+0.01]);
    translate([lug_x[1],0,0]) rotate([0,-90,0]) linear_extrude(lug_x[1]-lug_x[0])
        // (z, y) after the rotation: flat catch underneath, sloped cam on top.
        polygon([[hook_bottom,face+0.05],[hook_bottom,face-hook_depth],
                 [hook_bottom+0.55,face-hook_depth],[hook_top,face+0.05]]);
}

module polarity_cut(x,y,z,positive) {
    box(x-mark_stroke/2,x+mark_stroke/2,y-mark_size/2,y+mark_size/2,z-mark_depth,z+1);
    if(positive) box(x-mark_size/2,x+mark_size/2,y-mark_stroke/2,y+mark_stroke/2,z-mark_depth,z+1);
}

module base() {
    if(usb_clip) {
        assert(cells==2 && slim);
        usb_ph4(deck_top);
    }
    difference() {
        // Use the same 2D coordinate grid as slim_profile for the deck edges.
        if(slim) rotate([90,0,90]) linear_extrude(foot_l) offset(delta=0) square([base_w,deck_top]);
        else cube([foot_l,base_w,deck_top]);
        if(wire_channel) wire_cut();
        if(slim) for(i=[0:cells-1]) {
            polarity_cut(clip_ends[0]+3,cy(i),deck_top,false);
            polarity_cut(clip_ends[1]-3,cy(i),deck_top,true);
        }
    }
    if(slim) for(x=stations) translate([x-rib_w/2,0,0]) rotate([90,0,90])
        linear_extrude(rib_w) slim_profile();
    else translate([0,0,mount_lift])
        for(i=[0:cells-1]) for(x=stations)
            translate([x-rib_w/2,cy(i),0]) rotate([90,0,90])
                linear_extrude(rib_w) section_profile();
    if(slim) for(x=[clip_ends[0],clip_ends[1]-key_length])
        // Keep the outside of the reversal stop flush with the cradle.
        // The inner face and the gap to the keyed leg locate the frame.
        box(x,x+key_length,base_w-1.35,base_w,deck_top-0.1,key_top);
    difference() {
        union() {
            difference() {
                thermistor_post();
                if(wire_channel) // slot down the post's -Y half, from the cup to the groove
                    translate([thermistor_x-wire_w/2,mid_y-post_w/2-0.01,deck_top-wire_depth])
                        cube([wire_w,post_w/2+0.01,post_top-deck_top+wire_depth+1]);
            }
            lug();
            translate([0,base_w,0]) mirror([0,1,0]) lug();
        }
        if(wire_channel) wire_cut();
    }
}

module wire_cut() {
    // Open groove in the deck, nothing above it: under the post's slot, along
    // the post's -Y face to wire_exit_x, then straight out to the -Y edge.
    jog = mid_y-post_w/2-wire_w; // the run along X, just outside the post
    translate([thermistor_x-wire_w/2,jog,deck_top-wire_depth]) cube([wire_w,mid_y-jog,wire_depth]);
    translate([wire_exit_x-wire_w/2,jog,deck_top-wire_depth])
        cube([thermistor_x-wire_exit_x+wire_w/2,wire_w,wire_depth]);
    translate([wire_exit_x-wire_w/2,-1,deck_top-wire_depth]) cube([wire_w,jog+1+wire_w,wire_depth]);
}

// ---------- Part 2: contact frame ----------
// Built as polyhedra from explicit coordinates: 2D polygons are quantised by
// OpenSCAD, and faces meant to coincide then miss by microns, leaving slivers.
module box(x0,x1,y0,y1,z0,z1) {
    polyhedron([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],
                [x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],
               [[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]);
}

// Prism along Y from an XZ profile (listed anticlockwise in X-Z).
module prism_y(profile,y0,y1) {
    n = len(profile);
    polyhedron(concat([for(p=profile) [p[0],y0,p[1]]],[for(p=profile) [p[0],y1,p[1]]]),
        concat([[for(i=[0:n-1]) i]],[[for(i=[n-1:-1:0]) n+i]],
               [for(i=[0:n-1]) [i,n+i,n+(i+1)%n,(i+1)%n]]));
}

// Prism along X from a YZ profile (listed anticlockwise in Y-Z).
module prism_x(profile,x0,x1) {
    n = len(profile);
    polyhedron(concat([for(p=profile) [x0,p[0],p[1]]],[for(p=profile) [x1,p[0],p[1]]]),
        concat([[for(i=[n-1:-1:0]) i]],[[for(i=[0:n-1]) n+i]],
               [for(i=[0:n-1]) [i,(i+1)%n,n+(i+1)%n,n+i]]));
}

// Roof: fills the space above the cell shoulders from rail_z to the frame top,
// leaving an arc roof_clearance outside each cell (user: the first frame was
// too flimsy to hold a good contact). It stiffens the rails and joins each
// bar across most of its width instead of only at the three rails.
function roof_w(z) = sqrt(pow(fit_d/2+roof_clearance,2)-pow(z-axis_z,2));
function roof_arc(c,side) = [for(j=[0:roof_steps]) let(z=rail_z+(roof_edge_z-rail_z)*j/roof_steps)
                             [c+side*roof_w(z),z]];
module roof(x0,x1) {
    zt = roof_edge_z; s = roof_steps;
    right = roof_arc(cy(0),-1); left = roof_arc(cy(cells-1),1);
    prism_x(concat([[0,rail_z]],right,[[right[s][0],frame_top],[0,frame_top]]),x0,x1);
    for(i=[0:cells-2]) let(centre0=roof_arc(cy(i),1), centre1=roof_arc(cy(i+1),-1))
        prism_x(concat([for(j=[s:-1:0]) centre0[j]],centre1,
                       [[centre1[s][0],frame_top],[centre0[s][0],frame_top]]),x0,x1);
    prism_x(concat([for(j=[s:-1:0]) left[j]],[[base_w,rail_z],[base_w,frame_top],
                   [left[s][0],frame_top]]),x0,x1);
}

module bars(spread=0) {
    no = neg_out-spread; ni = neg_face-spread;
    pi = pos_face+spread; po = pos_out+spread;
    // XZ profiles with a lead-in chamfer on the inner bottom edge, extruded along Y.
    for(profile=[[[no,under_z],[ni-chamfer,under_z],[ni,under_z+chamfer],[ni,frame_top],[no,frame_top]],
                 [[pi,under_z+chamfer],[pi+chamfer,under_z],[po,under_z],[po,frame_top],[pi,frame_top]]])
        prism_y(profile,0,base_w);
    for(i=[0:cells-1]) translate([ni,cy(i),axis_z]) rounded_cap(dimple_d,dimple_h);
}

// Printed roof down. A continuous blade replaces the two narrow strips
// around the old window. Only the last 0.60 mm forms a retaining flat.
// Curve the leg into the roof inside the cell shoulder clearance.
module latch_leg(ends) {
    fillet = [for(i=[0:16]) let(t=i/16)
        [1.2+.95*t*t,rail_z-3+3*t]];
    profile = concat([[.65,deck_top+.1],[2.05,deck_top+.1],
                      [toe_y,4.05],[toe_y,toe_top],[nose_y,toe_top],
                      [2.05,5.05],[2.05,6.55],[1.2,8.75]],
                     // Thickened stem and a rounded release ridge. Set the
                     // toe 0.65 mm inboard to clear the B16 components.
                     fillet,[[2.15,frame_top],[-.3,frame_top],[-.3,9],
                             [-.64,8.55],[-.7,8.4],[-.7,8.05],
                             [-.64,7.9],[.65,6.55]]);
    prism_x(profile,ends[0],ends[1]);
    // As the frame prints upside down, carry the toe out first at both
    // ends. Its retaining face then spans a 6.9 mm bridge. Leave 0.25
    // each side of the base lug for assembly and release.
    for(span=[[ends[0],lug_x[0]-.25],[lug_x[1]+.25,ends[1]]])
        prism_x([[1.95,4.4],[toe_y,4.4],[toe_y,5.5],[2.05,6.55],[1.95,6.55]],
                span[0],span[1]);
}

module rails(spread=0) {
    // Start inside the bars, so no rail corner lands on a bar's outer edge.
    x0 = neg_out-spread+0.3;
    x1 = pos_out+spread-0.3;
    ni = neg_face-spread; pi = pos_face+spread;
    difference() {
        union() { for(k=[0:n_rails-1]) let(a=rail_ys[k], low=(k==0 || k==n_rails-1) ? deck_top+0.1 : mid_rail_z) {
            box(x0,x1,a[0],a[1],rail_z,frame_top); // full length, above the clip lips
            box(x0,-fit,a[0],a[1],under_z,frame_top); // beyond the foot, to the bar bottoms
            box(foot_l+fit,x1,a[0],a[1],under_z,frame_top);
            // Between the clip sections: edge legs to the deck, centre over the bead.
            ends = slim && k==n_rails-1 ? keyed_leg_x : leg_x;
            if(slim && k==0) latch_leg(ends);
            else if(slim && k==n_rails-1)
                translate([0,base_w,0]) mirror([0,1,0]) latch_leg(ends);
            else box(ends[0],ends[1],a[0],a[1],low,frame_top);
        }
        roof(x0,x1); }
        // Open both ends of each rail so copper can wrap around both sides.
        for(k=[0:n_rails-1]) {
            box(ni-0.5,ni+slot_d,rail_ys[k][0]-0.01,rail_ys[k][1]+0.01,under_z-1,slot_top);
            box(pi-slot_d,pi+0.5,rail_ys[k][0]-0.01,rail_ys[k][1]+0.01,under_z-1,slot_top);
        }
        // Snap windows and lead-in chamfers on the edge legs.
        if(!slim) for(k=[0,n_rails-1]) box(window[0],window[1],rail_ys[k][0]-0.01,rail_ys[k][1]+0.01,
                         window[2],window[3]);
        if(!slim) for(m=[0,1]) translate([0,m*base_w,0]) mirror([0,m,0])
            translate([leg_x[0]-1,rail_ys[0][1],deck_top+0.1]) rotate([0,90,0])
                linear_extrude(leg_x[1]-leg_x[0]+2)
                    polygon([[0.01,0.01],[0.01,-leg_chamfer],[-leg_chamfer,0.01]]);
        // Polarity recessed into the centre rail's top: minus at -X, plus at +X.
        polarity_cut(ni+mark_offset,mid_y,frame_top,false);
        polarity_cut(pi-mark_offset,mid_y,frame_top,true);
    }
}

module frame(spread=0) {
    rails(spread);
    bars(spread);
}

// ---------- Previews and probes ----------
module at_end(positive=false) {
    // Preview helper: local x with the bar's outer face at 0.
    if(positive) translate([pos_out,0,0]) mirror([1,0,0]) children();
    else translate([neg_out,0,0]) children();
}

module tape_preview() {
    // One continuous strip per end, folded onto the outside of the bar.
    for(positive=[false,true]) at_end(positive) {
        translate([end_t,0,tape_z]) cube([tape_t,base_w,tape_w]);
        for(s=[-1,1]) translate([0,s<0 ? 0 : base_w,0]) scale([1,s,1]) {
            translate([-tape_t,0,tape_z]) cube([end_t+2*tape_t,tape_t,tape_w]);
            translate([-tape_t,-5,tape_z]) cube([tape_t,5,tape_w]);
        }
        if(!positive) for(i=[0:cells-1]) intersection() {
            difference() {
                translate([end_t+tape_t,cy(i),axis_z]) rounded_cap(dimple_d,dimple_h);
                translate([end_t,cy(i),axis_z]) rounded_cap(dimple_d,dimple_h);
            }
            translate([0,0,tape_z]) cube([end_t+dimple_h+1,base_w,tape_w]);
        }
    }
}

module bead(inset=0) {
    translate([thermistor_x,mid_y,bead_z]) sphere(r=thermistor_d/2-inset,$fn=96);
}

module cell(i,lift=0) {
    translate([cell_start,cy(i),axis_z+lift]) rotate([0,90,0])
        cylinder(d=fit_d,h=cell_fit_l); // probes: the drawn-for cells
}

module probe_cells(lift=0) {
    for(i=[0:cells-1]) if(probe_cell<0 || probe_cell==i) cell(i,lift);
}

module preview_cells() {
    if(filled>0) for(i=[0:filled-1]) cell(i);
}

module contact_masks() {
    translate([cell_start-0.001,-1,deck_top-0.001])
        cube([neg_plane-tape_t-cell_start+0.002,base_w+2,fit_d+0.002]);
    translate([pos_face-0.001,-1,deck_top-0.001])
        cube([cell_end-pos_face+0.002,base_w+2,fit_d+0.002]);
}

module below_ends() {
    for(m=[0,1]) translate([m*foot_l,0,0]) mirror([m,0,0])
        translate([-40,-1,-1]) cube([40-0.01,base_w+2,under_z-0.01+1]);
}

module slab() translate([section_x-0.2,-1,-1]) cube([0.4,base_w+2,30]);

if(part=="build-parameters") echo([fit_d,thermistor_gap]);
else if(part=="base") base();
else if(part=="frame") frame();
// Turned over (rotate to preserve the key orientation).
else if(part=="frame-print") translate([0,base_w,frame_top]) rotate([180,0,0]) frame();
else if(part=="usb-sample") intersection() {
    base(); box(38,52,-12,3.5,-1,frame_top+1);
}
else if(part=="frame-taped") {
    // The frame as taped on the bench, with the strips in place.
    color("Goldenrod") render() frame();
    color([0.72,0.38,0.18]) tape_preview();
}
else if(part=="base-frame") intersection() { base(); frame(); }
// Straight-down, centred insertion. Even the bottom of the end bars is still
// 0.5 mm above the cell tops at this height. A reversed frame must already foul.
else if(part=="reversed-before-contact") intersection() {
    base();
    translate([foot_l,base_w,deck_top+fit_d+0.5-under_z]) rotate([0,0,180]) frame();
}
else if(part=="snap-retention") intersection() {
    base(); translate([0,0,0.3]) frame();
    if(slim) union() for(m=[0,1]) translate([0,m*base_w,0]) mirror([0,m,0])
        box(lug_x[0],lug_x[1],nose_y,toe_y,hook_bottom,5.5);
    else union() for(k=[0,n_rails-1])
        box(window[0],window[1],rail_ys[k][0],rail_ys[k][1],hook_bottom,hook_top);
}
else if(part=="interference") intersection() { union() { base(); frame(); } probe_cells(); }
else if(part=="unexpected-interference") difference() {
    intersection() { union() { base(); frame(); } probe_cells(); }
    contact_masks();
}
else if(part=="relieved-interference") intersection() {
    // Geometric proxy only: bars moved out by half the preload plus tape.
    union() { base(); frame(preload/2+tape_t); } probe_cells();
}
else if(part=="retention") intersection() {
    base(); probe_cells(0.8);
}
else if(part=="frame-retention") intersection() {
    frame(); probe_cells(0.8);
    // Only material above the clip sections can contribute. Exclude both bars
    // and the central snap legs, and measure the roof in the installed frame.
    box(0,rib_w,0,base_w,rail_z,frame_top+1);
}
else if(part=="footprint") intersection() {
    union() { base(); frame(); } translate([-50,-1,0]) cube([foot_l+100,base_w+2,0.01]);
}
else if(part=="below-ends") intersection() { union() { base(); frame(); } below_ends(); }
else if(part=="thermistor-clearance") intersection() { union() { base(); frame(); } bead(0.01); }
else if(part=="bead-cells") intersection() { bead(); probe_cells(); }
else if(part=="cross-section") {
    // Across the cells at section_x (12: through a clip section; 30: through the bead).
    color("SteelBlue") render() intersection() { base(); slab(); }
    color("Goldenrod") render() intersection() { frame(); slab(); }
    color([0.3,0.32,0.35]) render() intersection() { preview_cells(); slab(); }
    color("Firebrick") render() intersection() { bead(); slab(); }
}
else if(part=="section") {
    // Along the right-hand cell's axis.
    color("SteelBlue") render() intersection() {
        base(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
    color("Goldenrod") render() intersection() {
        frame(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
    color([0.72,0.38,0.18]) intersection() {
        tape_preview(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
    color([0.3,0.32,0.35]) intersection() {
        preview_cells(); translate([neg_out-2,cy(0)-0.2,0]) cube([pos_out-neg_out+4,0.4,30]);
    }
}
else {
    lift = part=="exploded" ? 25 : 0;
    color("SteelBlue") render() base();
    if(usb_clip) usb_ph4_envelope(deck_top);
    translate([0,0,lift]) {
        color("Goldenrod") render() frame();
        color([0.72,0.38,0.18]) tape_preview();
    }
    color("Firebrick") bead();
    if(part=="assembly" || part=="exploded") color([0.3,0.32,0.35]) preview_cells();
}
