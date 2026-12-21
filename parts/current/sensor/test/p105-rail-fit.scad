// Slice the actual edge rail across its M3 hole, outer wall on the bed.
fixture = true;
include <../src/sensor_box.scad>
translate([-42,0,91.5]) rotate([-90,0,0]) intersection() {
    p105_rail();
    block(26,58,60,95,-1,32);
}
