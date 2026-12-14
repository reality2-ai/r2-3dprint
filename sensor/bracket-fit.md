# MarikoNode 73 · printable bracket fit test

The same bracket fits the MarikoNode 73 case and the RAK cage.
All four bolts and all four thin clamp nuts have modelled right-hand
threads. Each turn moves the nut 1.5 mm. The nut has 0.25 mm radial
clearance for printing. These are plain threaded nuts without a
self-locking feature or spring washer.

Use this model on a bench with an empty, independently supported case.
It lets you try the slide, clamp sequence and keeper pin before ordering
steel. The plastic parts cannot establish rigidity, vibration transfer,
load capacity or lock security. Keep them off the bridge.

## Print

Open **trial.3mf** as a project in Bambu Studio first. It contains one
stud, a matching nut and a sample of the square socket. The nut should
pass over the ridge and thread freely by hand. Remove first-layer flare
and check that the two slotted arms in the 32 mm sample are free.

Insert from the wider opening on the top face as printed. The face
that touched the bed goes against the wall. Press the square end
straight into the sample until the shoulder seats.
The 0.5 mm ridge halfway along the key should snap into the 0.55 mm
groove inside the socket. The arms need to move about 0.30 mm each.
Check that a light tug does not dislodge the bolt. Push the tip out
from the back with a blunt 4 mm rod to release it. Stop if the plastic
whitens or cracks. This fit needs a physical trial on your printer.

Use matching versions of the bolts and plate. The older rigid sockets
cannot accept the new ridge. If the trial is tight, reduce `ridge` in
`bracket_fit.scad` by 0.05 mm and re-export the bolt. Keep it above
0.20 mm for retention. The nut uses a separate `slack` setting.
The trial parts are extras.

**kit.3mf** has all 14 pieces on one A1 mini plate. Both projects use
a 0.4 mm nozzle, generic PETG, 0.15 mm layers after the first, four walls
and no supports. Re-slice for your printer. Estimates are 11 g and 1 h 13 min
for the trial, 104 g and 5 h 50 min for the kit.

For individual STLs, use millimetres, 100% scale and the supplied orientation.

| Part | Quantity | Purpose |
| --- | ---: | --- |
| centre.stl | 1 | All four sockets on one 164 × 72 mm plate |
| end.stl | 2 | Extend the plate to 208 mm for the outer anchor holes |
| strip.stl | 2 | One pressure strip per column |
| stud.stl | 4 | Print upright on the hex head |
| nut.stl | 4 | Thin, matched plastic nuts |
| pin.stl | 1 | Keeper gauge with a flat for printing |

On a larger bed, **plate.stl** replaces the centre and both ends.
**check.stl** is the trial socket only. The square sockets, split ends,
pin flat and printed thread profile are specific to this mock-up.
For steel, use the drawing and DXFs. Leave the plate solid at all four
weld centres. Capture the strips and nuts before welding the bolt ends.

## Assemble

1. Lay the centre bed-side down with the row nearest a long edge at the top.
   The top row is 17 mm from that edge. Press the end tabs into the
   cutouts from above. Rotate one end 180° in the plane of the plate.
   You can leave both ends off for the slide test.
2. Pass two studs through each strip from the same side. Thread a nut
   onto each stud from its square end. Leave about 10 mm between each
   head's underside and the nearest face of the nut.
3. Press the four square ends fully into the plate with a flat of each
   hex head facing up. The head undersides sit 40 mm from the plate.
   Check all four ridges have engaged and the tips are recessed at the
   back. Leave the arms, nuts and strips free. No glue is needed.
4. Hold the plate upright. Push the strips back towards the plate and
   lower the empty case over the four heads. Advance the nuts evenly
   towards the heads until the strips just touch the case lips. Use
   finger pressure only. The printed pair advances 1.5 mm per turn.
   Do not mix it with metal M10 hardware.
5. Slide the pin from the antenna end through both eyes with its flat
   down. Check that the cross-hole clears the eye at the M8 end.
   To remove the case, withdraw the pin, back all four nuts off one
   turn, push the strips back and lift the case while supporting it.
