module half_mount(snug) {
    face = snug ? 99 : 99.2;
    // Bearing pad on the flat outside face of each post.
    polygon([[18.7,106.8],[18.7,100.1],[19.6,face],[25.5,face],
             [26.5,100.2],[26.5,107.5],[24.5,109.5],[17,109.5]]);
    // Long inside spring and return. Only the cam passes the post when
    // snapping in. The shoulder bears against the back at Y89.
    if (snug)
        // A short take-up ramp cams the front bearing pads onto the posts.
        // Beyond the ramp the near-square stop holds against pull-out.
        polygon([[12.2,106.4],[13.75,104.2],[13.75,85.8],[14.35,85.2],
                 [16.2,85.2],[18.25,87.8],[18.25,88.86],[17.62,88.90],
                 [16.94,89.35],[16.84,104.2],[17.7,105.8],[17.7,107.1]]);
    else polygon([[12.6,106.4],[14.1,104.2],[14.1,85.8],[14.7,85.2],
             [16.3,85.2],[17.95,87.6],[17.95,88.6],[16.75,88.8],
             [16.75,104.2],[17.7,105.8],[17.7,107.1]]);
}

// Both accessories fit the same unmodified opening between the posts.
// Print upside down to keep the relieved noses support-free. Turn over to fit.
module clip_mount(snug=false) {
    mirror([1,0,0]) difference() {
        linear_extrude(snug ? 4.6 : 4) offset(r=-.32) offset(r=.32) union() {
            translate([-22,105.8]) square([44,3.7]);
            for (s=[-1,1]) scale([s,1]) half_mount(snug);
            children();
        }
        // Keep the lifted lid clear even when the brace rests on the lower stop.
        translate([-55,0,0]) rotate([90,0,90]) linear_extrude(110)
            // 4.6 mm through the 5 mm window, 4 mm at the antenna jaws.
            if (snug) polygon([[82,3.2],[88.2,3.2],[89.6,4.6],[104,4.6],
                               [104.6,4],[135,4],[135,5],[82,5]]);
            else polygon([[82,3],[88.2,3],[89.3,4.1],[82,4.1]]);
    }
}
