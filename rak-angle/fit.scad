// Installed orientation, mm. Inspection only. Print rak-angle.3mf or rak-angle.stl.
// The bracket here is the actual print mesh. The box and radar are envelopes.
view_mode = "mounted"; // [mounted,section,exploded]
nut_d = 68;             // assumed maximum across corners
nut_h = 8;
hex_h = 18.5;
neck_d = 47.803;
neck_h = 17;
shelf_t = 4;
lift = view_mode=="exploded" ? 35 : 0;
$fn = 96;
$vpt = [0,0,view_mode=="section" ? 0 : 4];
$vpr = view_mode=="section" ? [90,0,0] : [98,0,61];
$vpd = view_mode=="section" ? 375 : view_mode=="exploded" ? 640 : 465;

module cutaway() {
    if (view_mode=="section") render(convexity=12) intersection() {
        children();
        translate([-100,0,-100]) cube([200,100,200]);
    } else children();
}

module rounded_box(w,l,h,r) {
    linear_extrude(h) offset(r=r) square([w-2*r,l-2*r],center=true);
}

// The round top of the radar enters the box. Its entire hex stays below it.
module rak() {
    color("#d3dedb") cutaway() difference() {
        rounded_box(100,150,34.5,12);
        translate([0,0,-1]) cylinder(d=53,h=10);
    }
    color("#254348") cutaway() translate([0,0,34.5]) rounded_box(99,149,1,11);
    color("#f2efe5") cutaway() translate([0,0,35.5]) rounded_box(100,150,9.5,12);
    color("#223554") cutaway() translate([0,0,45]) rounded_box(90,140,.15,5);
}

module sensor() {
    color("#495565") cutaway() union() {
        translate([0,0,hex_h]) cylinder(d=52.65,h=8.5);
        intersection() {
            cylinder(d=70,h=hex_h);
            cylinder(d=62/cos(30),h=hex_h,$fn=6);
        }
    }
    color("#7e8e9c") cutaway() translate([0,0,-neck_h]) cylinder(d=neck_d,h=neck_h);
    color("#a1b5be") cutaway() translate([0,0,-neck_h]) scale([18.3,18.3,9.65])
        intersection() { sphere(1); translate([-1,-1,-1]) cube([2,2,1]); }
}

module assembly() {
    color("#217167") cutaway() rotate([180,0,0]) import("rak-angle.stl",convexity=12);
    translate([0,0,lift]) {
        translate([0,0,hex_h]) rak();
        sensor();
    }
    color("#d69b42") cutaway() translate([0,0,-shelf_t-nut_h-lift]) difference() {
        cylinder(d=nut_d,h=nut_h,$fn=6);
        translate([0,0,-1]) cylinder(d=neck_d+.01,h=nut_h+2);
    }
}

assembly();
