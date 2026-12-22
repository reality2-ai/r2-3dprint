// USB harness pocket on the fixed two-cell base. With + upwards,
// local +X points up the cell, -Y right and +Z towards the lid.
module usb_ph4(deck,grip=0.25) {
    // KiCad Y 76.6..83.8. The 10 mm side parallels the battery wall.
    x0=43; x1=x0+5.6;
    inside=2.4;
    outside=inside+4.9;
    ceiling=deck+10.4;
    t=1.6;
    // The root spans the full 7.2 mm width and deck thickness. Beyond
    // the deck leave 1.15 mm for the adjacent cell wall to spring out.
    translate([x0-1.6,-outside-t,0])
        cube([x1-x0+1.6,outside+t+0.85,deck]);
    translate([x0-1.6,-inside,deck-0.1])
        cube([x1-x0+1.6,1.25,ceiling-deck+0.1]);
    // Narrow reaction shoulder at the wire end.
    translate([x0-1.6,-inside-0.9,deck-0.1])
        cube([1.6,1.1,ceiling-deck+0.1]);
    // Each lip grows inwards at 45 degrees. The outside jaw flexes
    // for insertion and has a short rib to grip the moulding.
    module jaw(d,sign,thick,flex) {
        nose=flex ? outside-inside-4.5+grip : 0;
        lip=flex ? 1.35 : 0.85;
        profile=[[0,deck-0.1],[-thick,deck-0.1],
                 [-thick,ceiling+1.5],[lip-0.9,ceiling+1.5],
                 [lip,ceiling+0.6],[lip,ceiling+0.4],[lip-0.4,ceiling],
                 [nose,ceiling],[nose,ceiling-1.7],[0,ceiling-1.7-nose]];
        translate([x0,-d,0]) rotate([90,0,90])
            linear_extrude(x1-x0) polygon([for(p=profile) [sign*p[0],p[1]]]);
    }
    jaw(inside,-1,1.25,false);
    jaw(outside,1,t,true);
}

module usb_ph4_envelope(deck) {
    // Illustrative shrouded header. Only the outer envelope was measured.
    color("Ivory") difference() {
        translate([43,-6.9,deck+0.2]) cube([6,4.5,10]);
        translate([44,-6.4,deck+0.7]) cube([5.1,3.5,9]);
    }
    for(i=[0:3]) color("Silver")
        translate([44,-4.9,deck+1.95+i*2]) cube([4.2,0.5,0.5]);
    for(i=[0:3]) color(["#474747","#368855","#bbbbbb","#bf4335"][i])
        translate([43,-4.65,deck+2.2+i*2]) rotate([0,-90,0]) cylinder(h=12,d=1.25,$fn=24);
}
