// Reuse the feet of the current 15/25/45 degree risers. The keyed
// carrier enters along X and ties the oppositely handed sockets together.
include <../integral/case.scad>
key_centres=[-22,22];
key_y=84.75;
key_width=8;
key_t=4;
running=.16;
module key_slot(x){
    w=key_width/2+running;
    d=key_t/2+running;
    translate([x,key_y,0]){
        block(-w,w,-d,d,75,100);
        block(-5,5,-d,d,75,80.15);
    }
}
module draw_key(reference=false){
    // Flat on the bed. Full-width head with a finger ledge on each side.
    // The two retaining shoulders only hold the keys down. The body
    // passes through the lip, carrier and shelf in double shear.
    w=key_width/2;
    // Keep the outer envelope. Narrow the 2.8 mm fork slot to 1.7 mm.
    // Two 0.52 mm detent deflections leave 0.66 mm nominal clearance.
    // Round the end and move it 1 mm towards the tips to shorten the spring.
    r=.85;
    root=reference ? [[1.4,77.25],[1.4,91],[.7,91.7],[-.7,91.7],[-1.4,91],[-1.4,77.25]] :
         concat([[r,77.25]], [for(a=[0:10:180]) [r*cos(a),90+r*sin(a)]], [[-r,77.25]]);
    rotate([90,0,0]) linear_extrude(key_t,center=true) polygon(concat([
        [-6.5,99.6],[6.5,99.6],[7.5,98.6],[7.5,97],[6.5,96],[w,96],
        [w,80.15],[4.68,79.12],[4.68,78.55],[3.75,77.25]],root,[
        [-3.75,77.25],[-4.68,78.55],[-4.68,79.12],[-w,80.15],[-w,96],
        [-6.5,96],[-7.5,97],[-7.5,98.6]]));
}
// Round the pull on all three exposed edges. The first 0.5 mm is a
// printable bevel on the bed, the inside rolls away under the fingertip.
module finger_pad(x,w) {
    module section(y,inset,span=w-4) {
        translate([x-w/2,y,46.4]) rotate([90,0,0]) linear_extrude(eps)
            offset(r=2-inset,$fn=32)
                translate([-span/2,0]) square([span,5]);
    }
    hull() {
        // Fade the bevel out at the sides so it meets the spring flush.
        section(99,.5,w-3);
        section(98.5,0);
        for(a=[0:10:90]) section(95.2-1.4*sin(a),1.4*(1-cos(a)));
    }
}

// Keep the full stop and the clearance to the antenna on the narrow pull.
module shoe_lock(edge) {
    x=edge-.20;
    w=edge>0 ? 4.9 : 8.4;
    // The narrow pull flows into the full 3.4 mm spring over 6 mm.
    // Beyond the spring, raise that curve 1:4 towards the case so the
    // rotating tip stays clear of the antenna. Retain the square stop.
    module flare(depth, rise) {
        multmatrix([[1,0,0,0],[0,1,rise,0],[0,0,1,0],[0,0,0,1]])
            linear_extrude(depth)
                polygon(concat([[x,58],[x,47],[x-w,47]],
                    [for(i=[0:24]) let(t=i/24)
                        [x-w-(8.4-w)*t*t*(3-2*t),52+6*t]]));
    }
    if(edge>0) {
        intersection() {
            block(x-8.4,x,86.35,99,50,58);
            union() {
                translate([0,99,0]) rotate([90,0,0]) flare(3.4,0);
                translate([0,95.6,0]) rotate([90,0,0]) flare(95.6-86.35,.25);
            }
        }
    } else block(x-w,x,86.35,99,50,58);
    block(x-8.4,x,95.6,99,58,edge<0?81:77);
    finger_pad(x,w);
}
// The flat print face is at Y99. Roll the semicircular end back by
// 0.9 mm there, spreading to full radius over the first 2.5 mm.
// Stretch only towards the free end of the slide. The other edge
// sets the clearance to the spring and stays at its original datum.
module rounded_post_end(extra) {
    r=slide_leg_w/2;
    module disc(x,y,z,r,depth) {
        translate([x,y,z]) rotate([90,0,0]) cylinder(r=r,h=depth);
    }
    translate([extra/2,0,0]) scale([1+extra/slide_leg_w,1,1]) hull() {
        for(s=[-1,1]) disc(s*(r-2),99,40.5,2,10);
        // The bottom of the post rolls under the neck at Z34.16.
        translate([0,0,34.16]) scale([1,1,.95]) {
            disc(0,96.5,0,r,7.5);
            for(i=[1:12]) let(t=i/12)
                disc(0,96.5+2.5*t,0,r-.9*t*t,eps);
        }
    }
}

// Viewed along the slide, round the two acute ends where each 45°
// ramp meets the back bearing face. Tangency limits outward growth
// to 1 mm per mm of print height after the 0.74 mm square return.
module slide_insert(x) {
    width=7.82;
    post=sign(x)*slide_lock_x;
    edge=post+slide_leg_w/2;
    extra=x+width-edge;
    radius=.5;
    cy=80.66+radius;
    cz=55.76-radius*(1+sqrt(2));
    arc=[for(a=[180:-5:45]) [cy+radius*cos(a),cz+radius*sin(a)]];
    yz_profile(x,width,concat([for(p=arc) [p.x,85-p.y]],
        [[84.84,33.42],[84.84,34.16],[89,34.16],
         [89,50.84],[84.84,50.84],[84.84,51.58]],
        [for(i=[len(arc)-1:-1:0]) arc[i]]));
    // Carry the same plane right through the post. Return to the
    // original width above the key, clear of the moving catch. Start
    // at the Z40.5 tangent so the insert cannot break the rolled edge.
    translate([post,0,0]) rounded_post_end(extra);
    translate([0,99,0]) rotate([90,0,0]) linear_extrude(10)
        polygon([[edge-1,40.5],[edge+extra,40.5],[edge+extra,51],
                 [edge,55],[edge-1,55]]);
}

module original_side(){
    difference(){
        union(){
            difference(){
                snap_shoe();
                // Replace the old single hooks and the open upper ramp.
                for(x=slide_x) {
                    block(x-.05,x+8.05,79,89,27,56);
                    // Remove the narrow remnant of the old 7.8 mm key too.
                    block(sign(x)*slide_lock_x+slide_leg_w/2,x+8.05,88.95,90,27,56);
                }
                block(-55,55,78,101,81,100);
            }
            for(x=slide_x) slide_insert(x);
            // A downward return engages the inner slope of the ridge.
            // The shelf under the carrier prevents the return riding up.
            translate([0,0,deck_z]) yz_profile(-44,88,[
                [88.2,-1.5],[99,-1.5],[99,14],[81.2,14],[81.2,7],
                [84,9.8],[85.5,9.8],[88.2,7.1]]);
        }
        for(x=key_centres) key_slot(x);
    }
}
// Keep the receiver feet and both spring roots at the original heights.
// Raise the complete shelf with its mitres and slots as one piece.
// The legs stay outside Y=89 through the lid's entire withdrawal path.
service_rise=10;
module side(){
    intersection(){
        original_side();
        union(){
            block(-54,45,80,100,27,75.9);
            block(-53,-16,89,100,75,81);
            block(16,44,89,100,75,81);
        }
    }
    // The short returns above the spring slots tie the roots into the
    // extensions. Leave the centre open for the short-end lid clip.
    for(s=[-1,1]) scale([s,1,1])
        block(17,43,89,99,76,76+service_rise+.5);
    translate([0,0,service_rise]) intersection(){
        original_side();
        block(-44,44,80,100,76,97);
    }
}
module deck(){
    difference(){
        union(){
            // Preserve the unobstructed riser tracks and the centre ribs.
            intersection(){
                snap_deck();
                block(-82,82,-80,80,-1,24);
            }
            // Restore the two ends up to the same R12 corners.
            linear_extrude(12) intersection(){
                offset(r=12) square([136,152],center=true);
                for(s=[-1,1]) scale([1,s,1]) block2d();
            }
        }
        // The second pair of tracks opens at either end. The same feet
        // enter from the low edge, with their toes in the deeper pockets.
        for(s=[-1,1]) translate([70.5*s,0,12]) rotate([0,0,90]){
            translate([-40,0,0]) foot_channel();
            for(t=[-1,1]) scale([t,1,1]){
                block(52,90,-6.65,6.65,-5.5,2);
                block(72.55,77.95,-6.65,6.65,-7.55,-5);
            }
        }
        for(s=[-1,1]) scale([1,s,1]){
            // Open intersections leave a tiny isolated pillar at the
            // front and a thin spur on the rear guide. Keep the toe floors.
            block(70.5,82,70.5,90,6.5,14);
            block(-82,-70.5,77.15,90,6.5,14);
            yz_profile(-90,134,[[80.99,6.55],[84,9.56],[85.5,9.56],[88,7.06],
                                [92,7.06],[92,14],[80.99,14]]);
            translate([0,0,-deck_z]) for(x=key_centres) key_slot(x);
        }
    }
}
module block2d(){translate([-81,79]) square([162,10]);}
if(model=="side") translate([0,0,99]) rotate([-90,0,0]) side();
if(model=="deck") deck();
if(model=="key" || model=="reference") translate([0,88,2]) rotate([90,0,0]) draw_key(model=="reference");
