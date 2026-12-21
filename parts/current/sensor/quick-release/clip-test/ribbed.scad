// Slide into the original Quick-release pocket. Same 12 mm width,
// upper face and 0.05 mm take-up as the smooth clasp. Print on its side.
use <../case.scad>
translate([0,67.675,6]) rotate([90,0,0]) strip(12,[
  [-4.85,59.60],[6,59.60],[7.6,61.2],[7.6,63.2],[6.95,63.2],
  // 4.1 mm spine and two tactile ribs within the old 7.6 mm envelope.
  [6.95,65.4],[7.6,66.05],[7.6,66.65],[6.95,67.3],
  [6.95,68.0],[7.6,68.65],[7.6,69.25],[6.95,69.9],
  [6.95,72.1],[7.6,72.1],[7.6,73.9],[6.1,75.4],[-6.4,75.4],
  [-7.2,74.6],[-7.2,74.05],[-3.2,73.05],[2.2,73.05],
  [2.85,72.4],[2.85,62.95],[2,62.1],[-1.25,62.1],
  // Steeper retaining face, same approach ramp and 0.45 mm detent.
  [-1.55,62.6],[-3.7,62.6],[-4.85,61.45]]);
