module half_mount() {
    // Bearing pad on the flat outside face of each post.
    polygon([[18.7,106.8],[18.7,100.1],[19.6,99.2],[25.5,99.2],
             [26.5,100.2],[26.5,107.5],[24.5,109.5],[17,109.5]]);
    // Long inside spring and return. Only the cam passes the post when
    // snapping in. The shoulder bears against the back at Y89.
    polygon([[12.6,106.4],[14.1,104.2],[14.1,85.8],[14.7,85.2],
             [16.3,85.2],[17.95,87.6],[17.95,88.6],[16.75,88.8],
             [16.75,104.2],[17.7,105.8],[17.7,107.1]]);
}

// Both accessories fit the same unmodified opening between the posts.
// Print upside down to keep the relieved noses support-free. Turn over to fit.
module clip_mount() {
    mirror([1,0,0]) difference() {
        linear_extrude(4) offset(r=-.32) offset(r=.32) union() {
            translate([-22,105.8]) square([44,3.7]);
            for (s=[-1,1]) scale([s,1]) half_mount();
            children();
        }
        // Keep the lifted lid clear even when the brace rests on the lower stop.
        translate([-30,0,0]) rotate([90,0,90]) linear_extrude(60)
            polygon([[82,3],[88.2,3],[89.3,4.1],[82,4.1]]);
    }
}
