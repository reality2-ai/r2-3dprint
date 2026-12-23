// Removable guide for the service end of the raised clipped solar mount.
// Fit by turning the printed part over. Small jaws towards the tree logo.
use <clip_mount.scad>
solar_d = 3.2;
sensor_d = 5.8;
$fn=64;

// The long arms flex in the plane of the print. The rounded inward beads
// capture the jacket, leaving running clearance in the seat for service.
module guide(d,wall,neck) {
    r=d/2+.28;
    half=r+wall/2;
    for (s=[-1,1]) scale([s,1]) {
        hull() {
            translate([half,109]) circle(d=wall);
            translate([half,118]) circle(d=wall);
        }
        hull() {
            translate([half,118]) circle(d=wall);
            translate([neck/2+wall/2,118+r+.45]) circle(d=wall);
        }
        hull() {
            translate([neck/2+wall/2,118+r+.45]) circle(d=wall);
            translate([half+.85,118+r+2.4]) circle(d=wall);
        }
    }
    translate([-half,108]) square([2*half,10-r]);
}
clip_mount() {
    // Tie each hook root into its pad. Stop 0.35 mm behind the bearing
    // face so the post still seats and the hook can flex for removal.
    for (s=[-1,1]) scale([s,1]) translate([16,99.55]) square([5,7]);
    // The shared 34 mm mounting opening faces the opposite direction here.
    for (s=[-1,1]) scale([s,1]) hull() {
        translate([-23,105.8]) square([3,3.7]);
        translate([-40.5,107.65]) circle(d=3.7);
    }
    translate([-38,0]) guide(solar_d,2,2.5);
    translate([38,0]) guide(sensor_d,2.25,4.9);
}
