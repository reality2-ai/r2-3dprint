# Clipped MarikoNode · B14 and B16

[Choose your printer](../../../../) · [A1 mini project](../../../../MarikoNode-A1-mini.3mf)

Before printing a shell, you can try the [single M10 track](../print/h2s/compact-track-test.3mf) on the upper bolt. Check the 2.4 mm retaining lip. Hold one hex flat upwards and check that the head seats fully without the shank touching the lip.

## One H2S project

Open [MarikoNode-H2S.3mf](../../../../MarikoNode-H2S.3mf) **as a project** in Bambu Studio to retain plate names, placement and object settings. Select and slice one plate at a time. The project uses a 0.4 mm nozzle, 0.20 mm Standard and ASA with supports off.

Print **four plates**. Choose a shell, the white lid and clips, one pair of uprights and one cradle. See the [plate guide by angle](../../../../), [3D model](../view/MarikoNode-73.html#Clipped) and [solar assembly and lid access](../tree-solar/). Keep the fine layer settings on the curved lips. The default B16, P105 and 25° outward combination uses **2, 3, 6 and 11**.

| Plate | Print | ASA | Estimate |
|---:|---|---:|---:|
| 1 | B14 shell, [two-cell holder with USB pocket](../view/MarikoNode-73.html#ClippedB14Battery) and two tube joiners | 238.5 g | 10 h 20 min |
| 2 | B16 shell, three-cell holder and two tube joiners | 242.8 g | 10 h 37 min |
| 3 | White outline lid, eight clips, antenna brace and optional cable guide | 63.0 g | 3 h 19 min |
| 4–12 | [Uprights, channel samples and cradles with their fasteners](../tree-solar/#print) | Varies | See table |
| 13 | [B16 A3 direct RJ45 pod](../a3.md) · bench fit only, cut two catch webs | 28.4 g | 1 h 41 min |
| 14 | Optional front tree, separately printable in a contrasting colour | 0.9 g | 24 min |

**B16 sensor socket** — Plate 2 has a recessed warning above the 8P8C socket. It reads **SENSOR ONLY / NO ETHERNET / NO PoE**. Keep this connection separate from network and PoE equipment. The [lettering](../src/sensor_warning.scad) uses 0.64 mm strokes cut 0.60 mm into the 3 mm wall and prints in the shell colour. Check the warning is legible after printing. B14 has a solid wall here.

Remove the four thin breakaway webs at the shell's side sockets before fitting the feet. One silicone tube joiner is a spare. The [bridge bracket](../bracket-fit.md) and metal hardware are separate.

Keep plate 3 in its saved layout. The lid sits face down in the centre and all eight lid clips have separate brims along the rear, away from the door. To replace just two clips, keep the middle two objects ending in `ribbed.stl` enabled and disable the rest of plate 3. To omit the cable guide, disable the object ending in `cable-clip.stl`. See [individual clip reprints](upgrades/) for the antenna brace and cable guide.

## Split mount reference

The following instructions and plate numbers apply to the [previous 12-plate H2S project](../../../archive/sensor/keyed/MarikoNode-split-rails-H2S.3mf). The A1 mini retains this assembly with [different plate numbers](../../../../). For the current H2S mount, follow the [curved-rail instructions](../tree-solar/).

Already printed an earlier keyed mount? See [retrofits](upgrades/) for the two taller sides or three-way tilt conversion. Earlier trials and standalone projects are in the [archive](../../../archive/sensor/).

[Split mount](../view/MarikoNode-73.html#Split) · [Open the offline cutaway viewer](Keyed.html)

## Remove the lid with the solar kit attached

[Two taller sides only · H2S](upgrades/Keyed-tall-sides-H2S.3mf) · [Single side STL](stl/side.stl) · [Offline cutaway](Keyed.html#lid)

Already have the keyed mount? Print the two identical replacement sides once for either board. The H2S estimate is **36.5 g ASA and 1 h 58 min**. Swap both sides as a pair during initial refitting. Reuse the shell, lid, clips, keys, carrier, risers, keepers and panel kit. Plate 4 already includes the taller pair.

The shelf now sits 13 mm above the closed lid. The feet and spring roots stay at their original height. The whole carrier and solar assembly sit 10 mm higher.

1. Support the box on the bench. Make sure you can reach the rear clips and have 150 mm of clear space in front. Ease the slack solar lead towards the USB side, clear of the lid's travel. Stop if it pulls on the gland or the panel.
2. Release all eight lid clips. Leave the four solar keys and the two keepers installed.
3. Lift the lid evenly by **8 mm** to clear the rim and relaxed tube. Keep it level and slide it **150 mm towards the tree logo**. Avoid dragging the skirt over the seal.
4. Check the tube is seated and clear of debris. Slide the raised lid back, lower it squarely and refit the clips in opposing pairs. Return the lead to its drip loop.

The [clearance check](service_check.py) covers both shells and all nine tilt settings. The viewer illustrates a loose cable. Verify actual slack, access to the clips, print tolerances and seal seating on the bench. The fixed carrier still limits access from directly above.

## Fit the case and carrier

This bench prototype replaces the single lower hook that let the side pieces tip away from the box. Each leg slides sideways under two opposing shoulders in the case. Each side piece has two release tabs. The carrier slides through both 88 mm guides with matching 45° faces. Four identical printable keys then lock the carrier to both sides. Both sides cannot slide off in the same direction.

The case, side pieces and carrier must be changed together. **The new feet do not fit the original integral-tab case.** The new case uses the eight thicker [ribbed lid clips](../quick-release/clip-test/ribbed.stl) with the [plain single-colour outline lid](../quick-release/stl/lid.stl). The seal and the four PCB screws are unchanged.

Use the shell from plate 1 or 2, the lid, clips and keys from plate 3 and the mount from plate 4. Remove the brim around the tabs, slots and key tips. The thin socket webs are part of the print project. The case STLs show the cleaned part.

1. Fit the silicone tube and eight lid clips. The [front tree](../integral/stl/front-inlay.stl) on plate 12 is optional.
2. Fit each side independently, turning the second 180° around the upright axis. Pull the release tabs just clear of the sockets, slide both feet sideways about 8 mm to their stops and let the tabs drop behind the sockets. Check both feet stay captured.
3. Slide the carrier from the front towards the bridge. Seat all four keys from above before installing the risers. Check the carrier cannot rock or slide back out. Stop if a spring cracks, whitens or stays bent. Remove the risers before pulling the keys.

## One pair of risers for three directions

Choose **6 for 15°, 7 for 25° or 8 for 45°**. Each plate holds two identical risers. The same pair works on either board in all three directions. You only need another pair if you change the angle.

The 45° pair sits 8 mm higher than the standard tilt calculation to clear the side pieces as the frame slides on. Its upper web stops at the spring root. The two parts lie diagonally on plate 8. Keep both flat on the bed.

Face the logo with the bridge behind the box. Keep the carrier, upper frame and panel facing the same way. The panel cable stays on the logo side. Turn **both risers together** to point their low ends in the chosen direction. Select the same direction in the [clipped viewer](../view/MarikoNode-73.html#ClippedSolar) and use **Riser** or **Keeper** to inspect the joint.

| Panel faces | Low ends / foot releases | High ends | Keeper positions |
|---|---|---|---|
| Away | Front logo | Bridge | Both on the bridge edge |
| Left | Service ports | Antenna end | Front and bridge edges at the antenna end |
| Right | Antenna end | Service ports | Front and bridge edges at the service end |

Assemble on the bench. **For right tilt, remove the external antenna whips before sliding the frame on or off.** The sockets stay in place. Refit the whips after installing the frame. The final fit clears the modelled antennas. Verify with the actual hardware, cable slack and access to the releases.

## Fit the upper frame and panel

Use the frame from plate 5 and two white keepers from plate 3. For a Voltaic P105, use the two identical rails on plate 9. For a DFRobot FIT0600, use plate 10 and follow the DFRobot steps below in place of step 3.

1. Clear the brim and check both springs on each riser. Slide both feet into the carrier from the selected low end towards the high end. Lift the foot tabs to clear the tracks, then let them seat. Pull back gently to check both locks. Press the upper tabs down and slide the empty frame along the sloping heads from low to high. Let each tab return fully into its pocket.
2. **Fit the two identical keepers before the panel.** Use only the two positions at the high end shown above. Start slightly low so the stepped lower jaw passes under the tab. Lift into place and slide the upper arm along the groove until its tip clicks into the recess. The outer ledge supports the thick tip for outward tilt. The raised inner pad supports the leaf for side tilt. Check that neither tab can release. See [Keeper](Keyed.html) for the outward section.
3. Fit one rail to each long panel edge, turning the second rail 180° in the panel plane. Pull both springs outwards and slide the panel with the rails from the logo side towards the bridge for all three tilt directions. Keep the cable clear. Check that both square catches seat. Stop if either spring binds or stays bent.
4. To change direction, support the panel, release both rails and slide the panel and rails together towards the logo. Lift the top arm of each keeper and pull out, lowering slightly to clear the tab. Release the upper tabs and slide the frame down the slope. Lift the foot releases and withdraw the risers towards the low end. Leave the carrier and keys in place. Turn both risers and repeat from step 1. Allow lead slack and avoid pulling on the gland or terminals.

## DFRobot FIT0600 alternative for the clipped B14 and B16

[Fitted preview](FIT0600.png) · [OpenSCAD](fit0600.scad) · [RF rail](stl/fit0600-rf.stl) · [USB rail](stl/fit0600-usb.stl)

Print plate 10 once per **280 × 150 mm** panel. Reuse the keyed upper frame, two keepers, risers and everything below them.

1. Place the [DFRobot panel](https://www.dfrobot.com/product-1775.html) face up with the cable outlet towards the front logo. Fit **RF** along the antenna side and **USB** along the service side. The labels are recessed into the inside edges. Both longer extensions point towards the cable. The catches line up with different positions in the frame.
2. Check that all four eyelets sit freely in the open pockets. The slot is 2.7 mm high for a nominal 2 mm sheet. The trial pockets allow 3 mm below the sheet. The fit check assumes Ø12 mm eyelets centred 7.5 mm from each corner edge. Check the actual fittings before applying force.
3. Install the keepers as above. Hold both rail catches out and slide the panel and rails together from the logo end towards the bridge. Check both catches seat and resist withdrawal. Allow cable slack through the full tilt range.

The CAD checks cover the three angles and three directions on both shells. The extra projection needs a physical check for flex and wind loading before field use.

## Stiffness comparison

The [key model](key_check.py) compares in-plane deflection using the printed cross-section and the same assumed elastic properties as the [earlier study](../strength.md). It represents two perimeter walls as a 0.8 mm border and counts only the 1.6 mm combined skins in the interior, ignoring the grid. The ideal solid case is a separate sensitivity check. The assembly clearances and friction are excluded.

| Section | Side force per arm for a 0.52 mm pinch | Mean movement under a 40 N side load on one key |
|---|---:|---:|
| Original, Standard model | 6.20 N | 0.690 mm |
| Revised, Standard model | 9.64 N | 0.394 mm |
| Original, ideal solid | 7.16 N | 0.516 mm |
| Revised, ideal solid | 12.00 N | 0.270 mm |

The pinch calculation fixes the head and pushes the shoulders inwards. Actual thumb force also depends on the ramps and friction. The second test applies the earlier study’s comparison load to one side of the key while restraining the opposite side at the guide and shelf. Results use 0.08 mm mesh spacing. The revised Standard results changed by less than 3% between 0.12 and 0.08 mm. The calculation estimates stiffness only. It cannot give a failure load or establish that the two-wall shell and carrier retain the same strength as the heavier set.

## Verification and rebuild

The rigid CAD tests check seated clearances, opposite stops, tipping around three assumed pivot heights, travel with the lower lugs retracted, estimated tab and key tip motion, and nominal riser and cable clearance at 15°, 25° and 45°. The key and tab motion is approximate. These checks cannot predict print shrinkage, usable hand force, wear, sealing, fatigue or wind resistance. Keep the trial on the bench until physically verified.

Use the parent project's CAD environment and Bambu Studio Flatpak. Run from this directory after generating the integral and quick-release assets and the ribbed clip. Set OPENSCAD, PYTHON and NODE_PATH to override local defaults.

```sh
sh shell.sh
sh mount.sh
sh upper.sh
python3 check.py
python3 upper_check.py
python3 side_check.py
python3 key_check.py
python3 fit0600.py
python3 service_check.py
python3 antenna_clip.py
python3 cable_clip.py
python3 ../scripts/preview/pod_a3.py
python3 ../tree-solar/study.py
python3 ../tree-solar/motion.py
python3 ../tree-solar/preview.py
python3 ../../battery-holder/scripts/usb_ph4.py
python3 ../../battery-holder/scripts/usb_view.py
python3 all_plates.py --slice-check
python3 check_projects.py
python3 preview.py
sh ../scripts/preview/pack.sh
```

The pack script embeds the current H2S viewer and runs `web.py` to export both split-mount GLBs and all joint sections for the main viewer. Rebuild the [bridge viewer](../scripts/preview/showcase/) afterwards to include the same B16.

The stiffness comparison uses scikit-fem, SciPy and Matplotlib. See the [archived trials](../../../archive/sensor/keyed/) for comparison prints and standalone rebuild commands.
