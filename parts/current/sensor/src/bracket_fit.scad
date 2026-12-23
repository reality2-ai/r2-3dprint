// MarikoNode 73 bench mock-up. All dimensions in mm. No structural use.
// Print separately at 100%. The threaded pieces are a matched plastic pair.
part = "assembly"; // [assembly,centre,end,stud,nut,clamp-plate,pin,plate,check]
slack = 0.25;      // radial relief in both female threads
pitch = 1.5;
mount_pitch = 1.25;
$fn = 64;

// Matched print threads. Start the cutter just outside the front face.
// The phase matches the end of a seated bolt after turning it head up.
module socket_cut() {
    translate([0,0,8.1]) rotate([180,0,0])
        rotate([0,0,-360*.1/mount_pitch]) thread(8.2,true,true);
}

module tab() {
    polygon([[-7,-7],[-7,7],[0,4],[1,4],[1,-4],[0,-4]]);
}

// All four stud centres are on a single solid plate. Only the outboard
// anchor holes are on the small removable ends.
module back(whole=false) {
    difference() {
        linear_extrude(8) difference() {
            square([whole?210:164,70],center=true);
            for(x=[-90,-60,0,60,90],y=[-25,25]) translate([x,y]) circle(d=8.6);
            // M3 pilots for the four-lug A3 sleeve. Local origin is plate centre.
            for(u=[-15,15],v=[-20,30]) translate([u,v]) circle(d=2.65);
            for(s=[-1,1]) {
                translate([90*s,0]) circle(d=8.6);
                if (!whole) for(y=[-13,13]) scale([s,1])
                    translate([82,y]) offset(delta=.23) tab();
            }
        }
        for(x=[-37.5,37.5],y=[-10,20]) translate([x,y,0]) socket_cut();
    }
}
module wing() {
    // Rotate a second copy 180 degrees in the plane for the opposite end.
    linear_extrude(8) difference() {
        union() {
            translate([82,-35]) square([23,70]);
            for(y=[-13,13]) translate([82,y]) tab();
        }
        for(y=[-25,0,25]) translate([90,y]) circle(d=8.6);
    }
}
module strap() {
    linear_extrude(3) difference() {
        square([30,60],center=true);
        for(y=[-15,15]) translate([0,y]) circle(d=11);
    }
}

// A right-handed, flat-crested ramp for FDM. The thread has the same
// advance per turn as the M10 stud. It is not a metal fastener profile.
module thread(h,inside=false,mount=false) {
    lead=mount ? mount_pitch : pitch;
    major=mount ? 4 : 5;
    n=48;
    rows=ceil(h*16/lead);
    function radius(z,a) =
        let(u=z/lead-a, t=abs(u-round(u))*pitch,
            r=major-min(mount?.50:.56,max(0,t-.09)))
        inside ? max(r+slack,major+.45-min(z,h-z)) : min(r,major-.62+h-z);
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
    // Positive stop at 40 mm under the head. The collar passes through
    // the M10 nut. The smaller thread ends 0.2 mm shy of the plate back.
    translate([0,0,45.85]) cylinder(d=9.1,h=.55);
    translate([0,0,46.38]) rotate([0,0,-360*.02/mount_pitch])
        thread(7.82,false,true);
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
else if (part=="end") translate([-90,0,0]) wing();
else if (part=="clamp-plate" || part=="strip") strap();
else if (part=="stud") stud();
else if (part=="nut") nut();
else if (part=="pin") trial_pin();
else if (part=="check") sample();
else if (part=="assembly") {
    color("DarkSlateGray") back();
    for(s=[-1,1]) {
        color("SlateGray") scale([s,s,1]) wing();
        // 40 mm from the plate to the underside of each bolt head.
        color("SteelBlue") translate([37.5*s,5,39.8]) strap();
        for(y=[-10,20]) translate([37.5*s,y,54.4]) rotate([180,0,0]) {
            color("Silver") stud();
            // The same nut at 41.4 seats against the plate at Z8.
            color("Coral") translate([0,0,41.4])
                rotate([0,0,360*(41.3-6.38)/pitch]) nut();
            // Match the helix at z=14.6 using the thread start offsets.
            color("Goldenrod") translate([0,0,14.6])
                rotate([0,0,360*(14.5-6.38)/pitch]) nut();
        }
    }
    color("Goldenrod") translate([-4,-20.8,29.8]) rotate([90,0,0]) rotate([0,180,0]) trial_pin();
} else assert(false,"Unknown bracket fit part");
