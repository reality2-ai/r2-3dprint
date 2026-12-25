// Fit study only. build.py supplies the common cradle modules and E3 dimensions.
// Local x = 115.7 - KiCad Y, y = 75.5 - KiCad X, z = board height - 2.3.
module probe_path(){
    // 5 x 8 mm clear window. Keep the edges away from both solder joints.
    translate([30,22,-1]) linear_extrude(25)
        offset(r=1,$fn=32) square([6,3],center=true);
}
module tray(){
    difference(){
        union(){
            cube([60,64,deck_top]);
            // Shift the latch bay towards smaller PCB Y, clear of J2.
            for(pair=[[0,39],[51,60]]) translate([pair[0],0,0])
                rotate([90,0,90]) linear_extrude(pair[1]-pair[0]) slim_profile();
            for(x=[39,51-key_length])
                box(x,x+key_length,base_w-1.35,base_w-0.05,deck_top-.1,key_top);
            lug();
            translate([0,base_w,0]) mirror([0,1,0]) lug();
        }
        probe_path();
        // Open side for J2, including vertical plug travel. Remove both
        // lips locally. The cell and the cradle floor still have support.
        box(29.2,38.2,62.25,66,-1,21);
        // Clear the SOIC heel and lands below the outer edge at U12.
        box(29,36,-1,2,-1,1.5);
        for(i=[0:2]){
            polarity_cut(42,cy(i),deck_top,false);
            polarity_cut(48,cy(i),deck_top,true);
        }
    }
}
module cover(){
    difference(){
        frame();
        probe_path();
    }
}
if(piece=="tray") tray();
if(piece=="cover") cover();
