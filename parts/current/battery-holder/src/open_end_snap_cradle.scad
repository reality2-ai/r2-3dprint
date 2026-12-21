// Open-ended two-cell cradle for cells soldered directly to their wiring.
// User request: the two-battery curved holder, on the raised platform of the
// single wired holder, keeping the holding clips but with NO ends. The ended
// two-cell holder does not fit as it is.
// There are no end walls, contacts, bumps, wire holes or polarity marks, and
// nothing here limits cell length: cells may protrude past either end.
// User revision: it is now just a clip, so it should be no longer than the
// batteries and may be shorter, but not too short. 60 mm is 4 mm below the
// shortest reported cell (64 mm) and 9 mm below the 69 mm protected cell.
// The raised platform now runs the full length, so there is no overhang.
// Nothing but clip friction and the user's soldered wiring restrains a cell
// along its axis. Diameter remains the previous 18 mm assumption.
cells = 2;
occupied_cells = 2;
part = "assembly"; // tray, empty, assembly, section, thermistor-section and build probes
probe_cell = -1; // build probes: -1 checks every lane, otherwise one lane index
cell_d = 18;
cell_l = 69; // preview only; the open ends accept shorter or longer cells
mount_lift = 1.4; // platform height below the floor, as the wired single holder
upper_l = 60; // overall length: shorter than every reported cell
base_l = upper_l; // mounting footprint; set shorter to restore a +X overhang
clip_inset = 0; // no end walls to clear: the clips run to both ends
floor_t = 1.8;
thermistor_slot = true;
thermistor_slot_w = 3.6; // user: the 3 mm groove was always a little tight
thermistor_slot_depth = 2;
shell_t = 1.6;
radial_clearance = 0.05;
rib_w = 24;
lip_angle = 25;
tip_round = 0.3;
between_shells = 0.8;
$fn = 128;

inside_r = cell_d/2+radial_clearance;
outside_r = inside_r+shell_t;
pitch = 2*outside_r+between_shells;
base_w = 2*outside_r+(cells-1)*pitch;
cell_z = floor_t+cell_d/2;
function cy(i) = outside_r+i*pitch;
cell_start = (upper_l-cell_l)/2; // preview: centred over the deck
thermistor_slot_x = base_l/2;
thermistor_slot_l = cy(0); // from the -Y edge to the first cell's centreline
thermistor_floor_t = mount_lift+floor_t-thermistor_slot_depth;
stations = [clip_inset+rib_w/2,upper_l-clip_inset-rib_w/2];
assert(cells>=1 && cells<=2 && occupied_cells>=0 && occupied_cells<=cells);
assert(probe_cell<cells);
assert(mount_lift>0 && upper_l>=base_l && clip_inset>=0);
assert(stations[1]-stations[0]>rib_w, "Leave a central access gap");
assert(!thermistor_slot || thermistor_floor_t>=1.2-0.000001,
       "Keep at least 1.2 mm beneath the thermistor");
assert(!thermistor_slot ||
       (thermistor_slot_x-thermistor_slot_w/2>stations[0]+rib_w/2 &&
        thermistor_slot_x+thermistor_slot_w/2<stations[1]-rib_w/2),
       "Keep the slot between the curved retaining sections");

module section_profile() {
    // Round the cut lip corners. Inner contact surface remains a smooth arc.
    offset(r=tip_round) offset(delta=-tip_round)
        polygon(concat(
            [for(a=[180-lip_angle:1:360+lip_angle])
                [outside_r*cos(a),cell_z+outside_r*sin(a)]],
            [for(a=[360+lip_angle:-1:180-lip_angle])
                [inside_r*cos(a),cell_z+inside_r*sin(a)]]));
}

module thermistor_groove(inset=0) {
    // Battery-facing groove, entering from the -Y (Y=0) edge as on the wired holder.
    translate([thermistor_slot_x-thermistor_slot_w/2+inset,
               -0.01,thermistor_floor_t+inset])
        cube([thermistor_slot_w-2*inset,thermistor_slot_l+0.01-inset,
              thermistor_slot_depth+0.01-2*inset]);
}

module cradle() {
    difference() {
        union() {
            // Full-length mounting face by default; any overhang is only at +X.
            cube([base_l,base_w,mount_lift+floor_t]);
            translate([0,0,mount_lift]) {
                cube([upper_l,base_w,floor_t]);
                for(i=[0:cells-1]) for(x=stations)
                    translate([x-rib_w/2,cy(i),0]) rotate([90,0,90])
                        linear_extrude(rib_w) section_profile();
            }
        }
        if(thermistor_slot) thermistor_groove();
    }
}

module cell(i,lift=0,through=false) {
    // "through" is a deliberately over-long cell: it proves both ends are open.
    translate([through ? -20 : cell_start,cy(i),cell_z+mount_lift+lift])
        rotate([0,90,0]) cylinder(d=cell_d,h=through ? upper_l+40 : cell_l);
}

module probe_cells(lift=0,through=false) {
    for(i=[0:cells-1]) if(probe_cell<0 || probe_cell==i) cell(i,lift,through);
}

module preview_cells() {
    if(occupied_cells>0) for(i=[0:occupied_cells-1]) cell(i);
}

if(part=="tray") cradle();
else if(part=="through-clearance") intersection() { cradle(); probe_cells(0,true); }
else if(part=="retention") intersection() { cradle(); probe_cells(0.8); }
else if(part=="footprint") intersection() {
    cradle(); translate([-1,-1,0]) cube([upper_l+2,base_w+2,0.01]);
}
else if(part=="overhang-clearance") intersection() {
    cradle(); translate([base_l+0.01,-1,-0.01])
        cube([upper_l-base_l+1,base_w+2,mount_lift]);
}
else if(part=="thermistor-clearance") intersection() { cradle(); thermistor_groove(0.01); }
else if(part=="section") {
    color("SteelBlue") render() intersection() {
        cradle(); translate([stations[0]-rib_w/2,-1,-1]) cube([rib_w,base_w+2,cell_d+10]);
    }
    color([0.3,0.32,0.35]) render() intersection() {
        preview_cells(); translate([stations[0]-rib_w/2,-1,-1]) cube([rib_w,base_w+2,cell_d+10]);
    }
}
else if(part=="thermistor-section") {
    color("SteelBlue") render() intersection() {
        cradle(); translate([thermistor_slot_x-0.2,-1,-1]) cube([0.4,base_w+2,cell_d+10]);
    }
    color([0.3,0.32,0.35]) render() intersection() {
        preview_cells(); translate([thermistor_slot_x-0.2,-1,-1]) cube([0.4,base_w+2,cell_d+10]);
    }
}
else {
    color("SteelBlue") render() cradle();
    if(part!="empty") color([0.3,0.32,0.35]) preview_cells();
}
