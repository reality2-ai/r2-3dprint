# Archived split solar entry experiment

The current [R16 assembly](r16.md) uses a PG7 and the W045 free end.
This earlier trial passed the P105 plug through the floor and kept the
joint inside. The following instructions apply only to that experiment.

## First print

Print **one solar-clip-pair** and **one solar-clip-coupon** as supplied,
flat skirt down at 100%. The pair contains both halves. Alternatively
print solar-clip-half twice. H2S ASA, 0.4 mm nozzle, supports off.
The coupon reproduces the floor seat. Test it with a spare length of
the same jacket before fitting electronics. Neither retention nor
weather sealing has been tested on printed parts.

| Check | Nominal mm |
| --- | --- |
| Axis from case centre | X +15, Y +57 |
| Floor | Ø12.8 bore, 2 land, Ø25 internal relief in 2.4 floor |
| Plug | Ø3.5 × 1.1, 9 barrel, 22.5 moulding, **Ø12 trial maximum** |
| Cable | **Ø3.2 trial**, loose Ø3.6 guide, Ø5.2 cup flaring to Ø5.8 |
| Clip | Ø23.6 drip edge, outside Z −7.2, tip Z +4.45 |
| Snap | 0.45 radial catch, 0.26 axial allowance before bedding |
| Internal joint | Axis parallel to X, Y +41, Z +25. Trial mouldings span X −30.5 to +20 |

Measure the widest collar, jacket at the intended seal, boot length,
seated exposure and printed bore. A Ø12 collar has only 0.4 radial
clearance before tolerances. Check the mating depth and polarity.
The [P105 drawing, sheet 2](https://voltaicsystems.com/content/P105_dwg.pdf#page=2)
gives the plug lengths. Collar diameter, taper and grip ribs in the
viewer are illustrative. The P110 needs its own panel carrier and
a separate cable reach check.

## Dry run and sealing

1. Check plug passage through the coupon without forcing. Try the keys
   and both catches dry. Check for layer cracks, whitening, a loose
   grip or poor seating. Verify release with the coupon before bonding.
2. Isolate power and remove both antenna fittings. Pass the intact
   plug through the bare floor. Mate it to the W045 inside and secure
   the joint clear of the radar and screw posts. Check both bends and
   leave slack for disconnection. Run the adapter to the right edge.
   Connect rear J10, then seat the board without trapping the cable.
   Wire the detached Phoenix plug, verify polarity and connect to J18.
3. With the board seated, bring the two halves around the jacket below
   the case, one rotated 180° about the cable. Start at least 12 apart
   along the cable. Slide the dovetails together until the skirts align.
   Push the flange straight up until both barbs seat. Check the plug has
   stayed fully engaged without load. Refit the antenna fittings last.
4. After a successful dry run, repeat with compatible flexible marine
   sealant. Test adhesion and cure on ASA and the actual jacket first.
   Wet both split faces and key edges sparingly. Pre-fill the inside cup
   all around the jacket before snapping home. Bed a continuous thin ring
   under the flange outside the slots, at radius 9–10. Wipe excess from
   the drip edge. Keep both springs, their slots and the boot clear.
   Avoid a bead thick enough to stop the catches engaging. Inspect the
   coupon after cure for voids, including the split and layer lines.
5. Tie the cable to the frame separately with a cushioned restraint.
   Keep a drip loop below the skirt and slack for service, clear of the
   radar face. Check actual reach for the chosen panel tilt. The clip
   guides the jacket. Do not rely on the solder feet or sealant to take
   cable tension. Inspect the far end for possible wicking inside the
   jacket. Test a cured coupon and empty case with dry witness paper
   after pull, flex, temperature and spray tests. Reject any leakage.

## Service

Isolate power, free the external restraint and provide slack. Both
antenna fittings overhang the board by 3.5 mm. With just the tails
removed, both nuts still clash at 8 mm of straight lift.

Disconnect the Phoenix plug and free the W045 from any restraints.
Lift the board clear after disconnecting its other leads. Support both
mouldings when unplugging the internal barrel joint. For ordinary PCB
service leave the floor seal intact. For panel replacement, first prove
release on a spare sealed coupon. The jacket cannot slide while bonded.

Separate the flange bedding with a plastic shim, staying outside the bore.
On the open coupon squeeze both barbs inward and press the insert out.
If the board blocks access, the trial sacrificial release uses two
blind rectangular pockets in the outside face, 7 mm either side of the
axis. Open only their 0.8 mm webs. Work two small flat probes against
the outer faces of the spring leaves, tipping them inward as you ease
the flange down. Keep the probes within the insert. Prove this on a
spare coupon first. Replace any pierced insert.

Free the flange, jacket and seam bonds with a blunt plastic tool.
Slide the keys apart, remove the halves, then withdraw the intact plug.
Stop if the insert binds. Never cut against the jacket. Renew and retest
the seal after opening.

## Rebuild

From the repository root run python3 sensor/scripts/solar_clip.py
after building the R16 base. Use --check-only to validate the released
meshes or --slice to regenerate both H2S projects. Keep the trial jacket
dimension in the OpenSCAD model and fit check in sync when adjusting.
