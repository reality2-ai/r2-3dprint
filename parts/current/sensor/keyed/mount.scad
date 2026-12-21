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
module original_side(){
    difference(){
        union(){
            difference(){
                snap_shoe();
                // Replace the old single hooks and the open upper ramp.
                for(x=slide_x) block(x-.05,x+8.05,79,88.96,27,56);
                block(-55,55,78,101,81,100);
            }
            for(x=slide_x){
                // The flared foot prints from the neck outwards at 45 degrees.
                // Short square returns catch behind both lips. Flat pads brace the foot at the back of the socket.
                yz_profile(x,7.82,[[80.66,29.24],[84.84,33.42],[84.84,34.16],[89.9,34.16],
                          [89.9,50.84],[84.84,50.84],[84.84,51.58],[80.66,55.76]]);
                // Carry the entire lower edge straight back to the bed.
                block(x,x+7.82,89,99,34.16,42);
            }
            // Reinforce the existing end catches, one per leg. Keep the
            // outboard release free of the receiver and the antenna.
            for(edge=[-slide_outer,slide_inner]){
                x=edge-.20;
                // 17 layers deep on a 0.20 mm bed. Continue over the
                // outboard anchor so the spring has no narrow neck.
                block(x-8.4,x,95.6,97,57,edge<0?81:77);
                block(x-(edge>0?4.9:8.4),x,95.6,97,50,57.1);
            }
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
