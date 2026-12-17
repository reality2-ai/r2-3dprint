# A2 slide-in pod · ASA

Choose **Bridge & pod → ASA pod** in the viewer. **Plate** shows the four
mounting screws. **Insert**, **Rails** and **Seated PCB** explain the
board fit. **Cap** separates the lower joint for inspection. The open
front in the two cutaways is only for viewing. Print the closed body.

The 28 × 28 × 1.6 mm A2 PCB and its two accelerometers are unchanged.
The integral back mounts directly to the plate. The body is 44.8 mm wide
and 17.8 mm deep. Including the lugs, it is 60.5 mm tall. Allow 20 mm
depth at the gland and about 87 mm overall height through the gland cap,
plus space for the cable and removal. This is a bench prototype. The heartbeat is recessed 0.6 mm into the front face.

## Parts per pod

| Quantity | Item | Notes |
| ---: | --- | --- |
| 1 | a2-slide-body | Print with the flat back on the bed |
| 1 | a2-slide-cap | Print with the recessed seal face down |
| 2 | a2-slide-key | Duplicate the single key on the plate. Print flat |
| 4 | M3 × 10 socket caps | Ø3.4 lug holes, 3.2 mm thick, 6.8 mm nominal engagement in plate |
| 2 | M3 × 10 socket caps | Bottom cap, 6.7 mm nominal engagement in blind pilots |
| 1 | Continuous flat gasket | a2-slide-seal-trial.dxf, millimetres. Ask the cutter about stock and tolerances |
| 1 | A2 PCB and captive harness | See vibration-pod.md for the eight-core cable and case socket |
| 1 | Trial PG7 gland and sealing washer | Verify actual thread, washer, cable diameter and fit first |

The PCB is retained by the edge keys and locating bumps. The H2S projects use ASA and a 0.4 mm
nozzle. Support is off. Inspect the first print for sag inside the rails,
seal groove and cable passage. Check the open end with a dummy PCB first.

## Plate

From the lower-left on the case side of the 208 × 72 × 8 mm plate, use
M3 × 0.5 at U88 and U119 on both V16 and V67. Keep both centre
anchor bores unused. The steel DXFs put the four Ø2.5 mm tap drills on
A2_M3_TAP_DRILL. Tap M3 × 0.5 through after drilling.

For the printed bracket, the H2S plate and A1 mini centre each include
four Ø2.65 mm pilots. Tap M3 × 0.5 before fitting the pod.
Keep all printed bridge hardware on an independently supported bench.

## Fit and service

1. Check the gland sample before opening up the Ø10.5 pilot in the cap.
   It leaves drill stock. Finish and tap for the actual gland, keeping
   the flat washer seat intact. Verify thread depth and engagement.
   Tap the two Ø2.65 blind body pilots M3 with a depth stop. Check that
   the two screws seat against the cap before reaching the hole bottoms.
2. Dry-fit first. Feed the captive cable through the loosened gland,
   cap and gasket before soldering. Check the wire fan and leave enough
   free cable to slide the cap back for service. Keep wires out of the
   PCB edge tracks. The illustration shows the assembled lead geometry.
3. Insert the board from below, components facing outwards and solder
   row last. Hold it about 0.8 mm above the rear rails while sliding,
   then lower the two upper Ø2.8 holes onto the 0.6 mm rises. The
   rises locate the PCB without forcing it over a rigid catch.
4. Slide the two narrow keys in taper first along the component-side
   edges. The nominal track is 3 mm high with 1.6 mm PCB and 1.3 mm
   keys. Measure the fit and adjust key thickness for the real print.
   Reject any rocking or bowing. Remove the keys before lifting the
   PCB off the rises for extraction. Never pull the board by the wires.
5. Fit the one-piece flat seal in the cap recess. The model sets a
   0.6 mm compressed gap. Verify free thickness, compression and
   groove fill with the material supplier. The sleeve projects 5.25 mm
   below the joint and 1.05 mm below the cap flange. Both screws lie
   outside the gasket. Tighten evenly from below, check that the flange
   seats and secure the gland. Confirm a continuous gasket imprint.
6. Install all four mounting screws before the keeper and main case.
   For service, support and remove the main case, withdraw the keeper
   and free the cable. Allow room below the pod to remove the cap and
   keys. A sealed, tensioned cable must be released before sliding it.

Test the empty enclosure for leakage after cable pull, heat cycling
and spray exposure. No ingress rating is established. Compare the
assembled pod with a rigid reference on the same plate under matched
excitation before relying on data. Check for resonances, movement,
fastener relaxation and changes in measured amplitude.
