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
pass over the square end and thread freely by hand. Test the square end
in the sample, too. Remove any first-layer flare before judging the fit.
If needed, adjust the nut's radial clearance with `slack` in
`bracket_fit.scad`. The trial parts are extras.

**kit.3mf** has all 14 pieces on one A1 mini plate. Both projects use
a 0.4 mm nozzle, generic PETG, 0.15 mm layers after the first, four walls
and no supports. Re-slice for your printer. Estimates are 7 g and 1 h 02 min
for the trial, 102 g and 5 h 37 min for the kit.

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

1. Lay the centre flat with the row nearest a long edge at the top.
   The top row is 17 mm from that edge. Press the end tabs into the
   cutouts from above. Rotate one end 180° in the plane of the plate.
   You can leave both ends off for the slide test.
2. Pass two studs through each strip from the same side. Thread a nut
   onto each stud from its square end. Leave about 10 mm between each
   head's underside and the nearest face of the nut.
3. Press the four square ends fully into the plate with a flat of each
   hex head facing up. The head undersides sit 40 mm from the plate.
   If necessary, retain the keys with a tiny dab of adhesive from the
   rear after checking alignment. Keep the nuts and strips free.
4. Hold the plate upright. Push the strips back towards the plate and
   lower the empty case over the four heads. Advance the nuts evenly
   towards the heads until the strips just touch the case lips. Use
   finger pressure only. The printed pair advances 1.5 mm per turn.
   Do not mix it with metal M10 hardware.
5. Slide the pin from the antenna end through both eyes with its flat
   down. Check that the cross-hole clears the eye at the M8 end.
   To remove the case, withdraw the pin, back all four nuts off one
   turn, push the strips back and lift the case while supporting it.
