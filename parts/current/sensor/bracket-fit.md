# MarikoNode 73 · printable bracket fit test

**Print two clamp-plate.stl parts**, one per vertical pair of bolts.
These are the pressure strips that clamp the case against the bolt heads.
Each is 30 × 60 × 3 mm with two Ø11 holes on 30 mm centres.
All three complete print kits include them. The corresponding steel cutting file
is pressure-strip.dxf.

The same bracket fits the MarikoNode 73 case and the RAK cage.
Each bolt takes two copies of the same printed nut. The inner **lock
nut** bears directly on the plate to resist the bolt unwinding. The
outer **clamp nut** pushes the pressure strip towards the case. There
is no recess or extra hardware behind the plate. The matched nuts move
1.5 mm per turn and have 0.25 mm radial clearance.

**Revision E** changes the plate, both ends, clamp plates, case tracks and A3 sleeve. Use these together. Keep the threaded studs, nuts and keeper from the previous screw-in kit.

Use this model on a bench with an empty, independently supported case.
It lets you try the slide, clamp sequence and keeper pin before ordering
steel. The plastic parts cannot establish rigidity, vibration transfer,
load capacity or lock security. Keep them off the bridge.

## Viewer

Choose **Printed bracket** and select **H2S · one piece** or **A1 mini**
in Assembled or Exploded. Both show the ASA pod mounted with four
real M3 × 16 screws. Tap all four Ø2.65 plate pilots M3 × 0.5 first.
Toggle the pod and screws under Parts to inspect the bare bracket.
Choose **Lock nut** to move the red nut through its last four turns.
**Thread section** shows where it seats against the plate. The colours
distinguish the jobs of the identical nuts in the viewer.

## Print

On the H2S open **thread-trial.3mf** first. Its four parts
take about 10.2 g and 1 h 30 min. If the trial fits, **bracket-16.3mf**
prints all 16 pieces, including the full 210 mm plate in one piece. The current slice estimates 92.4 g and 7 h 10 min.
Both ASA projects use a 0.4 mm nozzle,
0.15 mm layers and no supports. Print the ASA pod separately. With the one-piece plate skip assembly step 1.

On the full-size A1 start with [thread trial](print/bracket-fit/a1/thread-trial.3mf), then [one-piece kit](print/bracket-fit/a1/bracket-16.3mf). Use PETG, 0.15 mm layers and the supplied orientation. Skip assembly step 1. Follow the thread check below for both A1 printers.

On the A1 mini open **trial.3mf** first. Screw the narrow end of the bolt into the
printed sample from above until the shoulder seats. It advances 1.25 mm
per turn over 7.8 mm. Unscrew it. Slip both nuts over that smaller end
and turn them along the larger 1.5 mm pitch thread. Use fingers only.
Both female threads have 0.25 mm radial relief. Check for stringing and
first-layer flare if tight. Replace the old snap-in plate and studs
together. Try seating the inner nut against the sample before printing the full kit.

**kit.3mf** has all 18 pieces on one A1 mini plate. Both A1 mini projects use
a 0.4 mm nozzle, generic PETG, 0.15 mm layers after the first, four walls
and no supports. Re-slice for your printer. The current kit slice estimates 106.2 g and 5 h 56 min.

For individual STLs, use millimetres, 100% scale and the supplied orientation.

| Part | Quantity | Purpose |
| --- | ---: | --- |
| centre.stl | 1 | All four sockets on one 164 × 70 mm plate |
| end.stl | 2 | Extend the plate to 210 mm for the outer anchor holes |
| clamp-plate.stl | 2 | One pressure strip per column |
| stud.stl | 4 | Print upright on the hex head |
| nut.stl | 8 | Four plate lock nuts and four clamp nuts |
| pin.stl | 1 | Keeper gauge with a flat for printing |

On a larger bed, **plate.stl** replaces the centre and both ends.
**check.stl** is the trial socket only. The threaded bores, split ends,
pin flat and printed thread profile are specific to this mock-up.
For steel, use the drawing and DXFs. Leave the plate solid at all four
weld centres. Capture the strips and nuts before welding the bolt ends.

## Assemble

1. Lay the centre bed-side down with the row nearest a long edge at the top.
   The top row is 17 mm from that edge. Press the end tabs into the
   cutouts from above. Rotate one end 180° in the plane of the plate.
   You can leave both ends off for the slide test.
2. Pass two studs through each strip from the same side. Thread a nut
   onto each stud from its narrow end. Leave about 10 mm between each
   head's underside and the nearest face of the clamp nut. Thread on
   a second identical nut. Leave a few turns clear at the shoulder.
3. Screw the smaller ends into the four printed bores from the front.
   Hold the nuts clear of the strips while turning each bolt. Seat the
   shoulders by hand. The head undersides should sit 40 mm from the
   plate and the tips should be recessed by 0.2 mm. Hold each bolt
   stationary and finger-tighten the inner nut against the plate.
   Check the shoulder stays seated. Mark the nut and plate so you can
   spot movement. Keep the inner nuts in place during normal removal.
   The four smaller pilots take the recessed A3 mounting screws. Fit the pod before installing the keeper.
4. Hold the plate upright. Push the strips back towards the plate and
   lower the empty case over the four heads. Advance the nuts evenly
   towards the heads until the strips just touch the case lips. Use
   finger pressure only. The printed pair advances 1.5 mm per turn.
   Do not mix it with metal M10 hardware.
5. Slide the pin from the antenna end through both eyes with its flat
   down. Check that the cross-hole clears the eye at the service end.
   To remove the case, withdraw the pin, back the four clamp nuts off one
   turn, push the strips back and lift the case while supporting it.


## Test checks

Keep an independent support under the case. Check the marks, the
40 mm stand-off and the clamp contact before and after each run.
Stop if a mark moves, a thread slips, the plate bows or a lug cracks.
Printed threads can relax under sustained load and heat. The lock nuts
add friction. Their holding force under vibration has not been measured.

## Rebuild the bench projects

From this folder, use the [sensor CAD and Bambu Studio environment](keyed/#verification-and-rebuild). Run `python scripts/bracket_fit.py` after rebuilding the case and RAK STLs. Run `python scripts/bracket_projects.py` to export and slice the full kits, RAK cages and track samples for all three printers. Add `--printer a1` for the full-size A1 only. Run `python scripts/bracket_fit.py --check-only` to compare the packaged meshes with the STLs and check assembly travel.
