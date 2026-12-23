# RAK Unify solar box · Removable holder

The **bridge mount stays in place**. The one-piece cage replaces the 73 mm
case on the four existing M10 studs. It uses the same pressure strips, nuts,
through-pin and choice of padlock or split pin. The long side of the RAK box faces the bridge.
The holder stops below the solar lid, leaving the full panel exposed.

[Inspect the holder](view/MarikoNode-73.html#RAK) · [Underside](view/MarikoNode-73.html#RAKBelow) · [Holder only](view/MarikoNode-73.html#RAKCage) · [Lift off](view/MarikoNode-73.html#RAKLift)

![RAK solar enclosure on the existing bridge plate](images/compact-rak.png)

## Print and fit

For ASA, use the [H2S project](print/h2s/rak-cage.3mf) (242 g, 10 h 48 min).
The [track sample](print/h2s/compact-track-test.3mf) has the same tapered
slot as the cage. Check the [2.4 mm lip](view/MarikoNode-73.html#Tracks) and seat a
16 mm AF M10 head flat upwards. Check the shank clears the lip before
printing the full holder.

For PETG choose the [full-size A1 project](print/a1/rak-cage.3mf), [A1 mini project](print/rak-cage.3mf) or [STL](stl/rak-cage.stl).
The CAD ZIP puts both files together in the **RAK holder** folder.
The [assembly GLB](view/MarikoNode-73-rak.glb) shows how the purchased
hardware fits. The enclosure, fittings and radar are simplified.

- Print flat, open side upwards, with the two stud tracks standing upright.
  The part is 146 × 160 × 62.6 mm. The A1 mini slice with generic PETG,
  0.4 mm nozzle, 0.20 mm layers and supports off estimates 248 g and
  9 h 12 min. Check the short bridges over the screw heads and stud channels.
- Lower the 150 × 100 × 45 mm RAK box into the cage. Feed the protruding
  radar through the middle. The holder clears a centred Ø80 mm cylinder
  all the way down. This dimension applies only to the holder.
  The existing box carries and seals the radar. Its depth is unmeasured.
  The example shows the tip 44.65 mm below the box and 24.65 mm below
  the holder. Support the rails on the bench so the lens stays clear.
- Check the eight underside insert positions against your particular box.
  From the centre, four sit at X ±34.315, Y ±37 mm and four at X ±9,
  Y ±59.315 mm. The four innermost side inserts remain clear of the cage.
  The two ends leave room for the M8 and antenna. Their positions in the
  preview are illustrative.
- Trial fit eight M3 × 16 socket screws from below, without washers.
  A 10 mm web leaves 6 mm beyond the pad, including 2.6 mm of setback
  to the nominal insert face. This gives 3.4 mm of nominal engagement.
  Look for the M3x16 mark underneath. Check insert depth before tightening.
  Stop if a screw bottoms out. Check that the feet seat without rocking.
- With the plate nuts backed off, lower both tracks over the studs.
  Tighten the four clamp nuts evenly, then fit the same Ø6 × 150 mm
  keeper. Secure it with a padlock or a 3.2 × 16 mm 316 stainless split
  pin through the Ø3.5 mm hole. Spread the legs and check for rattle.
  For removal, remove the retainer, withdraw the keeper, release the
  clamps and lift the box and cage together. Use a fresh split pin on refit.
  The eight underside screws remain accessible.

![Bottom view showing the radar opening and eight fasteners](images/compact-rak-below.png)

**Bench prototype.** Check the actual radar holder, insert depth, cable
clearance and vibration response. The compact case load study does not
establish the strength of this holder. Field loads and print durability
remain untested.

## Rebuild and check

[OpenSCAD source](src/rak_cage.scad) uses the same track modules as
the compact case. Select `rak_part="cage"` to export the printed part.
Keep the source tree intact when extracting the CAD ZIP.

From the `parts/current` directory, use the existing sensor build environment.

```sh
python3 sensor/scripts/rak_cage.py
python3 sensor/scripts/rak_cage.py --check-only
sh sensor/scripts/preview/pack.sh
```

For the optional reference check, install `cadquery-ocp-novtk` and pass
`--vendor DIRECTORY` with RAK's [Unify D1 enclosure](https://rakwireless-downloads-center-prod.s3.eu-central-1.amazonaws.com/3D_File/WisBlock/Unify%20Enclosure/RAKBox-UO150x100x45/RAKBox-UO150x100x45%28D1%29_STEP.step)
and [solar cover](https://rakwireless-downloads-center-prod.s3.eu-central-1.amazonaws.com/3D_File/WisBlock/Unify%20Enclosure/RAKBox-UO150x100x45/rak-150x100x45-solarcover.stp)
saved as `rak-enclosure.step` and `rak-solar-cover.step`.
The geometric check uses the unmodified manufacturer's floor and the
external inserts. It does not model the user's drilled opening.
