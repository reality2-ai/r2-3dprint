// Remove the retaining pin and padlock before lifting. The bracket remains fixed.
fixture = true;
include <../src/sensor_box.scad>
travel = 85; // [0:1:100]
mounted(travel,travel==0);
%translate([-123,-135,-40]) cube([12,270,340]); // bridge reference only
