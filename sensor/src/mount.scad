// The long -X wall faces the vertical bridge plane X=-111. Lift in +Z.
// The case bottom remains completely unsupported and clear of the bracket.
tilt = part=="beam-15" ? 15 : part=="beam-35" ? 35 : compact && (part=="mounted" || part=="clamped" || part=="released" || part=="unclamped") ? panel_tilt : 25;
include <p105.scad>
// Legacy panel and common datum retained for the existing spacer STLs.
panel = [180,200,6];
panel_z = height + lid_t + 33 + panel.x/2*sin(tilt);
assert(tilt>=15 && tilt<=35 && panel.x*cos(tilt)>=108 && panel.y>=154);
assert(panel.x/2*cos(tilt)<=98,"Keep at least 10 mm between bridge and panel");
rail_pitch = 74;

module block(x1,x2,y1,y2,z1,z2) {
    translate([x1,y1,z1]) cube([x2-x1,y2-y1,z2-z1]);
}

module lock_cut(d=7) {
    translate([-82,-80,10]) rotate([-90,0,0]) cylinder(d=d,h=24);
}

// The upper M10 flats (or the tapped plate's upper washers) sit at Z=57.
// The 10 mm roof spans both side walls and joins the shell over the full width.
// The compact shell sits higher on the unchanged plate. Leave room
// under the lid skirt while retaining the 10 mm load-bearing roof.
plate_drop = compact ? 4.4 : 0;
track_seat = 57 - plate_drop;
lock_z = compact ? 7 : 10;
track_roof = 10;
track_width = 34;
head_slot = 20;
shaft_slot = 13;
haunch = 3;

include <compact_details.scad>
include <solar_slide.scad>

module bolt_track() {
    // The head runs from X=-63 to -56.6. Small radii break the internal
    // corners while keeping straight shoulders on both sides of the shank.
    front = -63.8;
    back = -55.5;
    module pocket_slice(z,w) {
        translate([(front+back)/2,0,z]) rounded([back-front,w],.8,eps);
    }
    difference() {
        if (compact) track_blank();
        else block(-69,-52,-track_width/2,track_width/2,0,track_seat+track_roof);
        block(-70,front+1,-shaft_slot/2,shaft_slot/2,-1,track_seat);
        // Taper only the last 3 mm into the roof. A 14 mm flat remains
        // above the 9.24 mm wide upper face of the hex.
        hull() {
            pocket_slice(-1,head_slot);
            pocket_slice(track_seat-haunch-eps,head_slot);
            pocket_slice(track_seat-eps,head_slot-2*haunch);
        }
    }
}

module side_tracks(studs=true) {
    for (s=[-1,1]) translate([0,s*rail_pitch/2,0]) {
        if (studs) {
            bolt_track();
            if (compact) track_roots();
        }
        else difference() {
            // Keep the open-ended dovetail for the earlier rail brackets.
            block(-69,-52,-17,17,0,57);
            translate([0,0,-1]) linear_extrude(59)
                polygon([[-70,-6.5],[-68,-6.5],[-63,-9],[-55.5,-12.75],
                         [-55.5,12.75],[-63,9],[-68,6.5],[-70,6.5]]);
        }
    }
    if (studs) {
        // Join each lug to the track. The compact eye has a 14 × 24 mm root.
        // On the compact case one headed pin passes through both bores.
        edge = (rail_pitch + track_width)/2;
        for (s=[-1,1]) translate([0,s*(edge+(compact?7:4)),0]) difference() {
            if (compact) keeper_eye();
            else block(-91,-51.8,-4,4,0,20);
            translate([-82,compact?-8:-5,lock_z]) rotate([-90,0,0]) cylinder(d=7,h=compact?16:10);
        }
    } else difference() {
        // The earlier rail brackets still need the single stacked lock eye.
        block(-91,-51.8,-65,-57,0,20);
        lock_cut();
    }
}

// Male keys and stops are cantilevered from the vertical backplate.
// Each lower stop bears ONLY on the outboard part of a side track.
module bridge_bracket() {
    difference() {
        union() {
            block(-108,-100,-104,104,-6,66);
            for (s=[-1,1]) translate([0,s*rail_pitch/2,0]) {
                translate([0,0,-6]) linear_extrude(63)
                    polygon([[-101,-5.75],[-68,-5.75],[-56.25,-11.625],
                             [-56.25,11.625],[-68,5.75],[-101,5.75]]);
                block(-72,-55,-15,15,-6,0);
            }
            // Positive snap above the rear rail. Pull towards +Y to lift.
            block(-70,-57,49,58,-6,0);
            translate([-68,0,0]) rotate([90,0,90]) linear_extrude(10)
                polygon([[54.8,-1],[57.6,-1],[57.6,64],[61,68],[61,73],
                         [54.8,73],[54.8,65],[51.6,60],[51.6,57.6],[54.8,57.6]]);
            block(-101,-73,-74,-66,-6,20);
        }
        lock_cut();
        for(y=[-90,90],z=[5,55]) translate([-110,y,z])
            rotate([0,90,0]) cylinder(d=8.6,h=12);
    }
}

// Alternative fabrication from straight stock. Overlaps of 0.1 mm
// join the solids for preview only. Cut lengths refer to mating faces.
// Positive-Y web carries a removable transverse pin above the sliding shoe.
module pin_bore(d=5.6) {
    translate([-65,15,60.5]) rotate([-90,0,0]) cylinder(d=d,h=49);
}

module metal_bracket() {
    difference() {
        union() {
            block(-108,-100,-104,104,-6,66);
            for (s=[-1,1]) translate([0,s*rail_pitch/2,0]) {
                block(-100.1,-59.9,-5,5,-6,66);
                block(-60,-56,-10,10,0,66);
                block(-72,-55,-15,15,-6,0);
            }
            block(-100.1,-73,-74,-66,-6,20);
        }
        pin_bore();
        lock_cut();
        for(y=[-90,90],z=[5,55]) translate([-110,y,z])
            rotate([0,90,0]) cylinder(d=8.6,h=12);
    }
}

// Flat plate with four M10 x 40 hex bolts, ends welded to the face.
// Show the nominal envelope only. Fixture the upper flats at Z=57.
module welded_bolts() {
    for(y=[-rail_pitch/2,rail_pitch/2],z=[20,49])
        translate([-103,y,z]) rotate([0,90,0]) {
            cylinder(d=10,h=40);
            translate([0,0,40]) rotate([0,0,30])
                cylinder(d=16/cos(30),h=6.4,$fn=6);
        }
}

// Alternative tapped backplate with four M6 stacks.
// Model tapped holes at pilot diameter. Bolt threads and socket detail omitted.
module at_studs() {
    for (y=[-rail_pitch/2,rail_pitch/2],z=[20,48])
        translate([0,y,z]) rotate([0,90,0]) children();
}

module plate(welded=false) {
    rear = welded ? -111 : -108;
    difference() {
        block(rear,rear+8,-104,104,-6,66);
        // Keep the original corners. Add a 120 mm pattern, centre pair
        // and mid-height end holes. The four stud lands remain solid.
        for (z=[5,30,55], y=(z==30 ? [-90,90] : [-90,-60,0,60,90]))
            translate([rear-2,y,z]) rotate([0,90,0]) cylinder(d=8.6,h=12);
        // A2 pod. Drill for a cutting tap, then tap through M3 x 0.5.
        for(u=[88,119],v=[16,67])
            translate([rear-2,u-104,v-6]) rotate([0,90,0]) cylinder(d=2.5,h=12);
        if (!welded) at_studs() translate([0,0,-109]) cylinder(d=5,h=10);
    }
}

// Z in the local coordinates of each stud is global X.
// One 28 mm spacer, stop washer, 8 mm spacer, capture washer, button head.
module studs() {
    at_studs() {
        translate([0,0,-105]) cylinder(d=6,h=45);
        translate([0,0,-100]) cylinder(d=10,h=28);
        translate([0,0,-72]) cylinder(d=18,h=2);
        translate([0,0,-70]) cylinder(d=10,h=8);
        translate([0,0,-62]) cylinder(d=18,h=2);
        translate([0,0,-60]) cylinder(d=10.5,h=3.3);
    }
}

module panel_plane() {
    translate([0,0,panel_z]) rotate([0,tilt,0]) children();
}

// Two identical transverse supports on the short ends. The 200 mm edges
// stay parallel to the bridge and the panel falls towards +X.
module beam() {
    foot = height+lid_t;
    difference() {
        if (compact) union() {
            compact_beam_blank();
            panel_plane() p105_head(-39,78);
            translate([0,0,foot]) spacer_key();
        }
        else union() {
            block(-53,53,-6,6,foot,foot+6);
            for(x=[-35,0,35]) intersection() {
                block(x-4,x+4,-6,6,foot+5,panel_z+100);
                panel_plane() block(-200,200,-7,7,-250,-2);
            }
            intersection() {
                panel_plane() block(-180,180,-6,6,-8,0);
                block(-54,54,-8,8,foot,panel_z+100);
            }
        }
        if (compact) translate([post_xy.x,0,foot]) blind_pilot(6,12);
        for(s=[-1,1]) {
            if (!compact) translate([s*post_xy.x,0,foot-1]) cylinder(d=3.6,h=8);
            translate([s*post_xy.x,0,foot+7]) cylinder(d=8,h=250);
            if (!compact) panel_plane() translate([s*24,0,-10]) cylinder(d=4.6,h=12);
        }
        if (compact) panel_plane() translate([-18,0,0]) blind_pilot(6,13.5);
        // Recess the angle into the up-facing web in print orientation.
        translate([0,(compact?riser_half:6)-.6,foot+15]) rotate([-90,0,0]) rotate([0,0,90])
            linear_extrude(.6+eps) text(str(tilt,"°"),size=4,halign="center",valign="center");
    }
}

module solar() {
    if (compact) cartridge(); else four(post_xy) cap_screw(6);
    translate([0,0,compact?deck_rise:0]) rotate([0,0,compact?solar_turn:0]) {
        color("DarkSlateGray") for(y=[-post_xy.y,post_xy.y]) translate([0,y,0]) beam();
        if (compact) {
            for(s=[-1,1]) translate([post_xy.x,s*post_xy.y,height+lid_t+6]) retainer(16,11.2);
            // Undo the heading in the sloping plane. The cable end stays outboard.
            panel_plane() rotate([0,0,-solar_turn]) p105_plate(solar_turn);
        } else color("MidnightBlue") panel_plane()
            block(-panel.x/2,panel.x/2,-panel.y/2,panel.y/2,0,panel.z);
    }
}

// Compact metalwork, in installed coordinates. The 150 mm smooth shaft
// passes through both eyes under the two lower bolt shanks. Cross-drill
// 7 mm from the free end, beyond the M8-side eye and the bearing span.
module through_pin() {
    difference() {
        union() {
            translate([-82,-81,lock_z]) rotate([-90,0,0]) cylinder(d=6,h=150);
            translate([-82,69,lock_z]) rotate([-90,0,0]) cylinder(d=12,h=4);
        }
        translate([-82,-74,lock_z-5]) cylinder(d=3.5,h=10);
    }
}

// ABUS 165/20 closed envelope, rounded up to 14 mm depth for clearance.
// The inner leg passes through the pin. Check the actual opening travel.
module pin_lock() {
    color("Silver") {
        for(y=[-74,-86]) translate([-82,y,-4]) cylinder(d=3,h=16.5);
        translate([-82,-80,12.5]) rotate([0,0,90]) rotate([90,0,0])
            rotate_extrude(angle=180) translate([6,0]) circle(d=3);
    }
    color("Goldenrod") block(-89,-75,-91.5,-68.5,-33,-4);
}

// Vibration fit trial only. Nuts and strips go on before the stud ends
// are fixed to the plate. The same holes serve both ends of a strip.
module pressure_strip() {
    difference() {
        block(-14,14,-27,27,0,3);
        for(y=[-14.5,14.5]) translate([0,y,-1]) cylinder(d=11,h=5);
    }
}
module track_clamps(backoff=0) {
    for(y=[-37,37]) translate([-68.2-backoff,y,30.1]) {
        color("CadetBlue") rotate([90,0,-90]) pressure_strip();
        for(h=[-14.5,14.5]) translate([-8,0,h]) rotate([0,90,0])
            color("Goldenrod") difference() {
                cylinder(d=16/cos(30),h=5,$fn=6);
                translate([0,0,-1]) cylinder(d=10,h=7);
            }
    }
}
module mounting_hardware(welded=true,clamp=false,locked=true) {
    assert(!clamp || (compact && welded));
    translate([0,0,-plate_drop]) {
        color("DarkSlateGray") plate(welded);
        color("Silver") if (welded) welded_bolts(); else studs();
    }
    if (clamp) track_clamps(locked ? 0 : 1.5);
}
module mounted(withdraw=0,locked=true,welded=true,clamp=compact) {
    mounting_hardware(welded,clamp && welded,locked);
    translate([clamp && welded && locked ? .8 : 0,0,0])
        mounted_case(withdraw,locked);
}
module mounted_case(withdraw,locked) {
    if (locked && compact) {
        color("Goldenrod") through_pin();
        pin_lock();
    }
    if (locked && !compact) color("Goldenrod") translate([-82,22,lock_z])
        rotate([-90,0,0]) cylinder(d=6,h=50);
    translate([0,0,withdraw]) {
        assembly();
        if (!r16_case) m8_fitting();
        antenna(lora_x,150);
        antenna(wifi_x,110);
        if (compact) factory_unit(); else radar_unit();
        solar();
    }
    if(locked && !compact) color("Goldenrod")
        for(z=[lock_z,lock_z+20]) translate([-82,-71,z]) rotate([-90,0,0]) cylinder(d=6,h=44);
}
