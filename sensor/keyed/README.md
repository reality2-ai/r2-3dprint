# Captured solar mount • B14 and B16

[Assembled B16](../view/MarikoNode-73.html#Clipped) · [Assembled B14](../view/MarikoNode-73.html#ClippedB14) · [Exploded](../view/MarikoNode-73.html#ClippedExploded) · [Open the offline cutaway viewer](Keyed.html) · [Compare two keys](Key-comparison-H2S.3mf) · [Test a complete side](Keyed-fit-H2S.3mf)

This bench prototype replaces the single lower hook that let the side pieces tip away from the box. Each leg slides sideways under two opposing shoulders in the case. Each side piece has two release tabs. The carrier slides through both 88 mm guides with matching 45° faces. Four identical printable keys then lock the carrier to both sides. Both sides cannot slide off in the same direction.

The case, side pieces and carrier must be changed together. **The new feet do not fit the original integral-tab case.** The new case uses the eight thicker [ribbed lid clips](../quick-release/clip-test/ribbed.stl) with the [plain single-colour outline lid](../quick-release/stl/lid.stl). The seal and the four PCB screws are unchanged. The original projects remain separate.

## One H2S project

Open [MarikoNode-Clipped-H2S.3mf](MarikoNode-Clipped-H2S.3mf) **as a project** in Bambu Studio to retain plate names, placement and object settings. Select and slice one plate at a time. The project uses a 0.4 mm nozzle, 0.20 mm Standard and ASA with supports off.

For a complete clipped enclosure and solar mount, print **six plates**. Choose **1 or 2**, print **3, 4 and 5**, choose **6, 7 or 8**, then choose **9 or 10**. For example, a B16 with the DFRobot panel at 45° uses **2, 3, 4, 5, 8 and 10**. Both panel options work with the same three tilt directions.

| Plate | Print | ASA | Estimate |
|---:|---|---:|---:|
| 1 | B14 shell, two-cell holder and two tube joiners | 238.0 g | 10 h 23 min |
| 2 | B16 shell, three-cell holder and two tube joiners | 243.4 g | 10 h 43 min |
| 3 | Single-colour outline lid and eight ribbed clips | 58.4 g | 3 h 04 min |
| 4 | Two taller sides, carrier and four keys | 101.9 g | 4 h 43 min |
| 5 | Upper frame and two keepers | 70.7 g | 3 h 12 min |
| 6 | Two 15° risers | 41.4 g | 2 h 09 min |
| 7 | Two 25° risers | 45.9 g | 2 h 19 min |
| 8 | Two 45° risers | 56.7 g | 2 h 46 min |
| 9 | Voltaic P105 rails | 75.6 g | 3 h 28 min |
| 10 | DFRobot FIT0600 rails, 280 × 150 mm | 93.2 g | 4 h 22 min |
| 11 | Optional B16 A2 vibration pod, cap and keys | 14.3 g | 1 h 02 min |
| 12 | Optional front tree, separately printable in a contrasting colour | 0.9 g | 24 min |

Remove the four thin breakaway webs at the shell's side sockets before fitting the feet. One silicone tube joiner is a spare. The bridge bracket and metal hardware are separate. Run `python all_plates.py` in the sensor build environment to regenerate and verify the project.

## Remove the lid with the solar kit attached

[Two taller sides only · H2S](Keyed-tall-sides-H2S.3mf) · [Single side STL](stl/side.stl) · [Try the lid slider](../view/MarikoNode-73.html#ClippedAccess) · [Offline cutaway](Keyed.html#lid)

Already have the keyed mount? Print the two identical replacement sides once for either board. The H2S estimate is **36.5 g ASA and 1 h 58 min**. Swap both sides as a pair during initial refitting. Reuse the shell, lid, clips, keys, carrier, risers, keepers and panel kit. The current common mount plate already includes the taller pair.

The shelf now sits 13 mm above the closed lid. The feet and spring roots stay at their original height. The whole carrier and solar assembly sit 10 mm higher.

1. Support the box on the bench. Make sure you can reach the rear clips and have 150 mm of clear space in front. Ease the slack solar lead towards the USB side, clear of the lid's travel. Stop if it pulls on the gland or the panel.
2. Release all eight lid clips. Leave the four solar keys and the two keepers installed.
3. Lift the lid evenly by **8 mm** to clear the rim and relaxed tube. Keep it level and slide it **150 mm towards the tree logo**. Avoid dragging the skirt over the seal.
4. Check the tube is seated and clear of debris. Slide the raised lid back, lower it squarely and refit the clips in opposing pairs. Return the lead to its drip loop.

The [clearance check](service_check.py) covers both shells and all nine tilt settings. The viewer illustrates a loose cable. Verify actual slack, access to the clips, print tolerances and seal seating on the bench. The fixed carrier still limits access from directly above.

## Start with the keys

[Key comparison plate](Key-comparison-H2S.3mf) · 4.9 g of ASA · 42 min

Open as a project in Bambu Studio. These bench plates use the H2S 0.4 mm nozzle, 0.20 mm Standard process, two walls, 15% grid, three bottom and five top layers. They keep the PolyLite ASA temperature and 9 mm³/s flow limit, with an outer brim. The case plate retains the logo bridge settings and the existing 90-top-layer override on the case body to fill the bridge bolt stops. No key or spring needs a special infill override.

The four small parts sit in one row. Slide the ridge into the guide and line up the holes. Remove all brim strands, especially between the fork tips. Try the original wide-slot key first. The **rightmost key with the narrower slot** is the new one. Insert each from the top until it seats, pull the joint sideways and lift the key by its head to release. Compare the resistance after several cycles. Stop if the fork whitens, cracks, remains bent or needs tools. The mount and full side test include only the new keys.

The slot narrows from 2.8 to 1.7 mm, leaving two 3.15 mm arms within the same 8 × 4 mm body. The split ends in a rounded root about 1 mm closer to the tips. The slide release springs are now 3.4 mm thick with extra material at the outer anchor. The guide, carrier and slot positions are unchanged.

## Test a complete side

The test uses the production side piece, two keys, a short carrier edge and a stand with the two case sockets at their actual spacing. Studio estimates 32.1 g and 2 h 05 min with the same Standard settings.

1. Remove the brim. **Snip out the thin vertical web at the open end of each socket** and trim the ends flush. Each 0.55 mm web supports the socket roof while printing. Check the two lips are clear. There are two webs on the stand and four on the full case.
2. Face the openings in the stand. Pull both release tabs just far enough to clear the socket faces. Line the flared feet up with the open ends of the slots. Slide them sideways approximately 8 mm to their stops and let both tabs drop behind the sockets.
3. **Test before adding the carrier.** Hold the stand down and pull the top of the side piece away from it. Check both feet stay captured, the tabs engage and the piece cannot walk sideways. Stop if either foot rolls out or a tab cracks or takes a set.
4. Slide the short carrier edge along the guide, ridge up, open end first. Seat the closed end against the stop. Both key slots should line up without force. Insert both keys from above until the heads sit on the guide. Check for rocking, upward movement and sideways withdrawal.
5. Lift the keys by the projecting ends of their heads. Slide the carrier back out. Pull both lower tabs clear and slide the side piece out sideways. Repeat the test several times. Keep the side piece and both keys for reuse if the fit is satisfactory.

## Full lower assembly

| H2S project | Contents | ASA | Estimate |
|---|---|---:|---:|
| [B14 shell](Keyed-B14-shell-H2S.3mf) | Case, outline lid and eight ribbed clips | 282.1 g | 12 h 25 min |
| [B16 shell](Keyed-B16-shell-H2S.3mf) | Case, outline lid and eight ribbed clips | 281.9 g | 12 h 30 min |
| [Common mount](Keyed-mount-H2S.3mf) | Two identical side pieces, carrier and four keys | 101.9 g | 4 h 43 min |

The H2S projects include the breakaway webs. The case STLs in this directory represent the cleaned part for fit checks. Use the [existing front tree](../integral/stl/front-inlay.stl) if wanted. Fit the silicone tube and the eight lid clips first. Seat each side piece independently, turning the second 180° around the upright axis. Slide the carrier from the front towards the bridge. Seat all four keys before installing risers. Remove the risers before pulling the keys.

## One pair of risers for three directions

**Already printed the keyed mount?** Print both plates of [Keyed-upgrade-H2S.3mf](Keyed-upgrade-H2S.3mf) once. Plate 1 replaces the carrier (63.0 g, 2 h 54 min). Plate 2 replaces the upper frame and two keepers (70.7 g, 3 h 12 min). Keep your existing flat-printed outward risers, side pieces, four keys and panel rails. The old short-jaw keepers cannot lock a transverse riser. If printing from scratch the current mount and panel projects already include the replacements.

**One angle, one pair.** Reuse the matching [integral risers](../integral/stl/) or print just one plate from [Keyed-risers-H2S.3mf](Keyed-risers-H2S.3mf). Each plate holds two identical risers printed flat without supports. The same set works on B14 and B16. You only need another pair if you change the angle.

| Plate | Tilt | Pair of risers | ASA | Time |
|---|---|---|---:|---:|
| 1 | 15° | [beam-15](../integral/stl/beam-15.stl) × 2 | 41.4 g | 2 h 09 min |
| 2 | 25° | [beam](../integral/stl/beam.stl) × 2 | 45.9 g | 2 h 19 min |
| 3 | 45° | [beam-45](../integral/stl/beam-45.stl) × 2 | 56.7 g | 2 h 46 min |

The 45° pair sits 8 mm higher than the standard tilt calculation to clear the side pieces as the frame slides on. Its upper web stops at the spring root. The two parts lie diagonally on plate 3. Keep both flat on the bed.

Face the logo with the bridge behind the box. Keep the carrier, upper frame and panel facing the same way. The panel cable stays on the logo side. Turn **both risers together** to point their low ends in the chosen direction. Select the same direction in the [clipped viewer](../view/MarikoNode-73.html#ClippedSolar) and use **Riser** or **Keeper** to inspect the joint.

| Panel faces | Low ends / foot releases | High ends | Keeper positions |
|---|---|---|---|
| Away | Front logo | Bridge | Both on the bridge edge |
| Left | Service ports | Antenna end | Front and bridge edges at the antenna end |
| Right | Antenna end | Service ports | Front and bridge edges at the service end |

Assemble on the bench. **For right tilt, remove the external antenna whips before sliding the frame on or off.** The sockets stay in place. Refit the whips after installing the frame. The final fit clears the modelled antennas. Verify with the actual hardware, cable slack and access to the releases.

The crossing tracks add 15 minutes for B14 and 17 minutes for B16 across the mount and panel projects, relative to the previous outward-only Standard plates. Added material is under 1 g per set.

## Plate 3 · P105 panel and battery holder

Open one of these standalone projects in Bambu Studio. Each includes one upper frame, two identical rails, two identical keeper clips, both halves of the battery holder and two silicone tube joiners. One joiner is a spare.

| H2S project | Holder | ASA | Standard estimate | Previous Integral plate 3 |
|---|---|---:|---:|---:|
| [B16 panel](Keyed-B16-panel-H2S.3mf) | Three cells | 166.0 g | 7 h 20 min | 13 h 25 min |
| [B14 panel](Keyed-B14-panel-H2S.3mf) | Two cells | 160.4 g | 7 h 05 min | 13 h 01 min |

The time saving includes changing to the two-wall Standard process above with 15% grid, a 5 mm brim and supports off. The rail springs increase from 2.6 to 3.4 mm thick. The two removable keepers block the riser release tabs. Use the new frame and rails together. The old frame lacks the keeper pockets.

1. Clear the brim and check both springs on each riser. Slide both feet into the carrier from the selected low end towards the high end. Lift the foot tabs to clear the tracks, then let them seat. Pull back gently to check both locks. Press the upper tabs down and slide the empty frame along the sloping heads from low to high. Let each tab return fully into its pocket.
2. **Fit the two identical keepers before the panel.** Use only the two positions at the high end shown above. Start slightly low so the stepped lower jaw passes under the tab. Lift into place and slide the upper arm along the groove until its tip clicks into the recess. The outer ledge supports the thick tip for outward tilt. The raised inner pad supports the leaf for side tilt. Check that neither tab can release. See [Keeper](Keyed.html) for the outward section.
3. Fit one rail to each long panel edge, turning the second rail 180° in the panel plane. Pull both springs outwards and slide the panel with the rails from the logo side towards the bridge for all three tilt directions. Keep the cable clear. Check that both square catches seat. Stop if either spring binds or stays bent.
4. To change direction, support the panel, release both rails and slide the panel and rails together towards the logo. Lift the top arm of each keeper and pull out, lowering slightly to clear the tab. Release the upper tabs and slide the frame down the slope. Lift the foot releases and withdraw the risers towards the low end. Leave the carrier and keys in place. Turn both risers and repeat from step 1. Allow lead slack and avoid pulling on the gland or terminals.

## DFRobot FIT0600 alternative for the clipped B14 and B16

[H2S plate for both rails](Keyed-FIT0600-H2S.3mf) · [Fitted preview](FIT0600.png) · [OpenSCAD](fit0600.scad) · [RF rail](stl/fit0600-rf.stl) · [USB rail](stl/fit0600-usb.stl)

Print this plate once per **280 × 150 mm** panel. It uses 93.2 g ASA and takes an estimated 4 h 22 min on the H2S Standard profile with the outer faces down and supports off. Reuse the keyed upper frame, two keepers, risers and everything below them. If starting from scratch, skip the two P105 rails on plate 3 and keep the other parts.

1. Place the [DFRobot panel](https://www.dfrobot.com/product-1775.html) face up with the cable outlet towards the front logo. Fit **RF** along the antenna side and **USB** along the service side. The labels are recessed into the inside edges. Both longer extensions point towards the cable. The catches line up with different positions in the frame.
2. Check that all four eyelets sit freely in the open pockets. The slot is 2.7 mm high for a nominal 2 mm sheet. The trial pockets allow 3 mm below the sheet. The fit check assumes Ø12 mm eyelets centred 7.5 mm from each corner edge. Check the actual fittings before applying force.
3. Install the keepers as above. Hold both rail catches out and slide the panel and rails together from the logo end towards the bridge. Check both catches seat and resist withdrawal. Allow cable slack through the full tilt range.

Run `python fit0600.py` in the sensor build environment to regenerate the STLs, test the clearances and slice the plate. The CAD checks cover the three angles and three directions on both shells. The extra projection needs a physical check for flex and wind loading before field use.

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
python3 plates.py --full
python3 panel_plates.py
python3 direction_plates.py
python3 preview.py
sh ../scripts/preview/pack.sh
```

The pack script runs `web.py` to export both keyed GLBs and all joint sections for the main viewer. Rebuild the [bridge viewer](../scripts/preview/showcase/) afterwards to include the same B16.

The stiffness comparison uses scikit-fem, SciPy and Matplotlib. To regenerate a five-wall comparison set separately, run `python3 plates.py --full --heavy`.
