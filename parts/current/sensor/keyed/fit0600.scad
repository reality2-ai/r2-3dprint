// Alternative long-edge rails for the 280 x 150 x 2 mm DFRobot FIT0600.
// Panel coordinates match upper.scad. +X is the logo and cable end.
use <upper.scad>
model = "assembly";
rf = true;

module fit0600_hook(){
    // Reuse the complete lower dovetail, leaf, catch and bearing lands.
    intersection(){
        firm_rail();
        block(-67,101,75.9,93,-1,17.5);
    }
}

module fit0600_rail(radio){
    // The frame sockets are staggered. Rotate the hooks as on the P105,
    // but extend BOTH panel seats towards +X to keep the bridge end short.
    if(radio) fit0600_hook();
    else translate([36,0,0]) mirror([1,0,0]) fit0600_hook();

    difference(){
        intersection(){
            union(){
                block(-98,192,60,91.5,17,22.5);
                block(-98,192,75.8,91.5,21,27);
                block(-98,192,69.5,91.5,25.2,29.2);
                // End stops and wider support pads under the flexible sheet.
                for(x=[-98,188]) block(x,x+4,45,91.5,17,29.2);
                for(x=[-69,163]) hull(){
                    translate([x,0,0]) block(-14,14,60,65,17,22.5);
                    translate([x,0,0]) block(-7,7,32,33,17,22.5);
                }
            }
            translate([47,92,23.1]) rotate([90,0,0]) linear_extrude(61)
                offset(r=2,$fn=32) square([286,8.2],center=true);
        }
        // Open above the eyelets, with 3 mm relief below the sheet.
        for(x=[-94,171]) block(x,x+17,30,75.8,19.5,31);
        // Recess on the inside edge, facing upwards during printing.
        translate([31,60,19.75]) rotate([90,0,0]) scale([radio?1:-1,1,1])
            linear_extrude(1.2,center=true)
                text(radio?"RF":"USB",size=3.1,halign="center",valign="center",
                     font="Liberation Sans:style=Bold",$fn=24);
    }
}

// Print each outer face flat. The two channel lips build vertically.
if(model=="fit0600") translate([0,0,91.5]) rotate([-90,0,0])
    translate([-47,0,-15]) fit0600_rail(rf);

if(model=="assembly"){
    color("#467477") upper_frame();
    color("#197c70") fit0600_rail(true);
    color("#197c70") mirror([0,1,0]) fit0600_rail(false);
    // Illustrative face and cable outlet. Only the rails are printed.
    color("Ivory") difference(){
        block(-93,187,-75,75,22.5,24.5);
        for(x=[-85.5,179.5],y=[-67.5,67.5])
            translate([x,y,21]) cylinder(d=8,h=5,$fn=40);
    }
    color("#232b3c") for(i=[0:9]) translate([-73+21*i,0,0])
        block(0,20,-62,62,24.5,24.6);
    color("#262829"){
        block(139,169,-15,15,24.5,34);
        translate([169,0,29]) rotate([0,90,0]) cylinder(d=3,h=40,$fn=24);
    }
    color("Goldenrod") for(x=[-85.5,179.5],y=[-67.5,67.5])
        translate([x,y,21]) difference(){
            cylinder(d=11,h=5,$fn=40);
            translate([0,0,-1]) cylinder(d=7,h=7,$fn=40);
        }
}
