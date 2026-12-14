// MarikoNode 73 bench mock-up. All dimensions in mm. No structural use.
// Print separately at 100%. The threaded pieces are a matched plastic pair.
part = "assembly"; // [assembly,centre,end,stud,nut,strip,pin,plate,check]
slack = 0.25;      // radial relief in the nut only
key = 5.6;
socket = 6;
ridge = 0.5;       // height above each key flat, 0.30 snap past the mouth
groove = 0.55;     // depth into each socket wall
pitch = 1.5;
$fn = 64;

// A flat crest and two 45-degree ramps. The narrow end overlaps the
// underlying square. Keep the diagonal small enough to clear the nut.
module belt(width, rise, half_flat) {
    hull() for (side=[-1,1]) {
        translate([0,0,side*half_flat])
            cube([width+2*rise,width+2*rise,.02],center=true);
        translate([0,0,side*(half_flat+rise+.05)])
            cube([width-.1,width-.1,.02],center=true);
    }
}

// Two arms flex in the layer plane. The fixed sides guide the key in
// the rear half. Relieve their front halves only, to admit the ridge.
// The shoulder bears on the front (+Z) face. Print with the rear down.
module socket_cut() {
    translate([0,0,4]) {
        cube([socket,socket,8.4],center=true);
        belt(socket,groove,.30);
        translate([0,0,2.1]) cube([socket,socket+2*groove,4.2],center=true);
    }
    for (s=[-1,1]) scale([s,1,1])
        translate([0,0,-.2]) linear_extrude(8.4) {
            // Free the tip below the key. Round both slot ends at the root.
            translate([socket/2-.1,-socket/2-1.1]) square([3.4,1.1]);
            for (x=[socket/2-1.1,socket/2+2.2]) {
                start=x<socket/2 ? socket/2-.1 : -socket/2-1.1;
                translate([x,start]) square([1.1,12-start]);
                translate([x+.55,12]) circle(r=.55,$fn=24);
            }
        }
}

module tab() {
    polygon([[-7,-7],[-7,7],[0,4],[1,4],[1,-4],[0,-4]]);
}

// All four stud centres are on a single solid plate. Only the outboard
// anchor holes are on the small removable ends.
module back(whole=false) {
    difference() {
        linear_extrude(8) difference() {
            square([whole?208:164,72],center=true);
            for(x=[-90,-60,0,60,90],y=[-25,25]) translate([x,y]) circle(d=8.6);
            for(s=[-1,1]) {
                translate([90*s,0]) circle(d=8.6);
                if (!whole) for(y=[-13,13]) scale([s,1])
                    translate([82,y]) offset(delta=.23) tab();
            }
        }
        for(x=[-37,37],y=[-10,19]) translate([x,y,0]) socket_cut();
    }
}
module wing() {
    // Rotate a second copy 180 degrees in the plane for the opposite end.
    linear_extrude(8) difference() {
        union() {
            translate([82,-36]) square([22,72]);
            for(y=[-13,13]) translate([82,y]) tab();
        }
        for(y=[-25,0,25]) translate([90,y]) circle(d=8.6);
    }
}
module strap() {
    linear_extrude(3) difference() {
        square([28,54],center=true);
        for(y=[-14.5,14.5]) translate([0,y]) circle(d=11);
    }
}

// A right-handed, flat-crested ramp for FDM. The thread has the same
// advance per turn as the M10 stud. It is not a metal fastener profile.
module thread(h,inside=false) {
    n=48;
    rows=ceil(h*16/pitch);
    function radius(z,a) =
        let(u=z/pitch-a, t=abs(u-round(u))*pitch,
            r=5-min(.56,max(0,t-.09)))
        inside ? max(r+slack,5.45-min(z,h-z)) : min(r,4.38+h-z);
    points=[for(k=[0:rows],j=[0:n-1])
        let(z=h*k/rows, angle=j*360/n, r=radius(z,j/n))
            [r*cos(angle),r*sin(angle),z]];
    faces=concat([[for(i=[0:n-1]) i]],
        [for(k=[0:rows-1],j=[0:n-1]) each
            let(a=k*n+j,b=k*n+(j+1)%n)
            [[a,a+n,b+n],[a,b+n,b]]],
        [[for(i=[n-1:-1:0]) rows*n+i]]);
    polyhedron(points=points,faces=faces,convexity=40);
}
module stud() {
    cylinder(d=16/cos(30),h=6.4,$fn=6);
    translate([0,0,6.38]) thread(40.02);
    translate([0,0,46.35]) linear_extrude(7.85) square(key,center=true);
    translate([0,0,50.4]) intersection() {
        belt(key,ridge,.30);
        rotate([0,0,45]) cube([key*sqrt(2),key*sqrt(2),3],center=true);
    }
}
module nut() {
    difference() {
        cylinder(d=16/cos(30),h=5,$fn=6);
        translate([0,0,-.1]) thread(5.2,true);
    }
}
module trial_pin() {
    // Flat on the bed. Turn the cross-hole upright when checking the case.
    translate([0,0,2.2]) difference() {
        union() {
            translate([-77,0,0]) rotate([0,90,0]) cylinder(d=12,h=4);
            translate([-73.1,0,0]) rotate([0,90,0]) cylinder(d=6,h=150.1);
        }
        translate([70,0,-5]) cylinder(d=3.5,h=10);
        translate([-80,-10,-12.2]) cube([160,20,10]);
    }
}
module sample() {
    difference() {
        translate([0,0,4]) cube([32,32,8],center=true);
        socket_cut();
    }
}
if (part=="centre") back();
else if (part=="plate") back(true);
else if (part=="end") translate([-89.5,0,0]) wing();
else if (part=="strip") strap();
else if (part=="stud") stud();
else if (part=="nut") nut();
else if (part=="pin") trial_pin();
else if (part=="check") sample();
else if (part=="assembly") {
    color("DarkSlateGray") back();
    for(s=[-1,1]) {
        color("SlateGray") scale([s,s,1]) wing();
        // 40 mm from the plate to the underside of each bolt head.
        color("SteelBlue") translate([37*s,4.5,39.8]) strap();
        for(y=[-10,19]) translate([37*s,y,54.4]) rotate([180,0,0]) {
            color("Silver") stud();
            // Match the helix at z=14.6 using the thread start offsets.
            color("Goldenrod") translate([0,0,14.6])
                rotate([0,0,360*(14.5-6.38)/pitch]) nut();
        }
    }
    color("Goldenrod") translate([-4,-20.8,29.8]) rotate([90,0,0]) rotate([0,180,0]) trial_pin();
} else assert(false,"Unknown bracket fit part");
