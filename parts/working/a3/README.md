# A3 downward jack fit study

[Plain plug and short skirt](short-study.glb) · [Wider hood envelope](hood-study.glb) · [Rebuild and check](study.py)

These isolated review models show clearances. Keep A2 for printing. No seal, retention or waterproof rating is established here. Run `python study.py` using the sensor CAD environment to regenerate the two local GLBs. Put OpenSCAD on PATH or set `OPENSCAD`. The PCB outline follows the sibling r2-pcbs Bridge Vibration concept. U runs across the plate, V upwards from its lower edge, and D out towards the case. Coordinates below are in mm. The script subtracts 104 from U.

## Sensor warning

Both GLBs include **SENSOR ONLY / NO ETHERNET / NO PoE** cut directly into the `Shell` mesh. Look from +D towards the plate, with +V up. The [same lettering](../../current/sensor/src/sensor_warning.scad) appears above the socket on the clipped B16. The skirt text is centred at U104, V−25 on the D32.4 face. Its 32.34 × 13.24 mm outline leaves 1.88 mm to the lower rim and to the floor level. A 0.4 mm recess leaves 1.8 mm of material. A trial slice of this upright section with a 0.4 mm nozzle and 0.20 mm layers preserved all three rows. Verify on a physical print once the rest of the pod is resolved.

## Fit and access

The 28 mm sensor head and the wider jack cannot pass through the 14 mm PCB neck. Assemble the PCB and jack with the recessed floor, support the sensor head against the rear carrier and bring the shell over the assembly from the case side. The two side catches sit under the floor against a matching internal ledge. The skirt is open underneath with rear access to the plug release below the steel. Remove the main case and keeper for pod assembly.

- Sensor positions remain U108 V44 and U97.9 V45.9. The PCB spans D6.6–8.2. The 14 mm neck runs between V8 and V28, with a 24 mm lower section to V−10.5. Check fillets, routing and the real component heights.
- The [Amphenol MRJR538101](https://www.amphenol-cs.com/product/mrjr538101.html) faces down on a flat PCB. The [jack drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/mrjr53xxx1.pdf) informs a simplified solid. Seat V−14, outside floor V−16.5, nose V−22.9, rim V−33.5. The 17 mm skirt extends 10.6 mm beyond the nose. D16.95 assumes a 1.3 mm standoff. Confirm actual location and diagonal screw orientation looking from outside before drilling.
- The [optional hood](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/musbrahd2xx1xx.pdf) requires a wider skirt. The 40 × 25 face and 86.3 length fit the opening in the wider study. Two additional Ø6 × 6 bosses (orange) would allow 5 mm blind depth. They clear the PCB and widened seat but overlap the conservative rectangular jack envelope. The casting has stepped corners, so verify against STEP or a sample before deciding. Do not tap the 2.5 mm floor alone for the hood.
- The four previous M3 mounting centres and Ø10 driver envelopes clear. The 5.2 combined ear thickness leaves 4.8 nominal engagement on M3 × 10. Verify retention and vibration coupling. The Ø6.5 keeper sweep and clipped case lift pass. Leave both centre anchor holes vacant.
- The lower spanner swing of ±18° hits the skirt. A 36° outward swing hits the case. **0–24° outwards from vertical** clears the modelled shell and adjacent hardware at both clamp settings. Check that the actual thin tool can operate through this small arc.

Before printing, design the rear gasket and both floor junctions, positive PCB registration and restraint, clip lead-ins and preload. Verify gasket compression, solder and tail space, hand access, plug release, cable bend, spray, drainage and vibration response on a bench sample. The GLBs omit these details. The port carries sensor signals only. Never connect Ethernet or PoE.
