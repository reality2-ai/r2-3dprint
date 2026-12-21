# Archived trial · MarikoNode 73 with built-in releases

**For a new build, use the [current clipped H2S project and plate guide](../keyed/#one-h2s-project).** The instructions below refer to the earlier trial.

[Open the offline viewer](../../../archive/sensor/integral/Integral-tabs.html) · [B14 model](../../../archive/sensor/integral/Integral-B14.glb) · [B16 model](../../../archive/sensor/integral/Integral-B16.glb) · [Individual STLs](stl/)

Open [Empty case](../../../archive/sensor/integral/Integral-tabs.html#empty) to inspect the four PCB posts and the rounded corners of the six-tab prototype. To compare the newer keyed design, select **Clipped** in the [main viewer](../view/MarikoNode-73.html#Clipped) and switch between B14 and B16.

Choose **Front logo** for a close-up. Switch **Clip-in tree** and **Two-colour lid** independently. The viewer opens with the contrasting front and the single-colour outline lid. [Choose the matching H2S plate](#front-and-lid-logos).

Select **Highlight tabs** to locate the flexible parts. Orange marks the parts that move. Each tab prints in one piece with its parent, in one colour. Choose **Lid section**, **End shoe**, **Riser** or **Panel rail** to inspect the joints. The detail views use the same geometry for both boards.

![Section through a riser and its two sliding tracks](riser-section.png)

This is a separate bench prototype for the P105 at **15°, 25° or 45° facing away from the bridge**. It uses six lid hooks, two on each long side and one on each short end, and twelve solar catches. The four M3 × 10 PCB screws remain. The radar, gland and bulkhead fittings retain their own nuts. The steel mount, keeper, bridge clamps and separate vibration pod are outside the scope of this kit.

The four tall corner columns from the original top-screw lid are gone. The four shorter PCB standoffs remain on their 75 × 97 mm centres. The inner slope under the seal starts 0.6 mm below the outer flare to avoid a ledge in the rounded corners. The gasket path and PCB mounting positions are unchanged.

## Six-hook revision

The previous four-hook lid released under a light pull even with the silicone tube in place. Use the **new lid and new case together**. The old rim has no end pockets and its four side pockets are too shallow for this lid. The new pockets are blind and outside the seal. Four hooks sit at X = ±61 mm, Y = ±61 mm. Two more sit at X = 0, Y = ±85.5 mm. Each uses a 2.8 mm thick spring and an 11 mm wide tooth with 2 mm of nominal overlap. Check the gap along the entire seal, especially midway down each long side.

The [replacement pair of shoes](../../../archive/sensor/integral/Integral-shoes-H2S.3mf) can be tried on a four-hook or six-hook base. Each rigid key now reaches 3.3 mm further down the socket. A 2.6 mm thick spring on **each leg** catches behind its own socket. The centre spring is supported at both ends so its square lug can engage the carrier in either orientation. The carrier and upper frame are unchanged. The stronger risers and panel rails fit their existing tracks. The lower and upper riser springs are now 2.6 and 2.8 mm thick. Each panel rail uses a 2.6 mm double-ended spring with a central square lug. Pull at its centre to release it.

Plate 3 contains the reinforced [two-part battery holder](../../battery-holder/README.md). Both sizes have 2 mm contact bars with a 2.1 mm copper exit on each side of each bar. Print the base and top as a pair. For a short trial, use the [two-cell plate](../print/h2s/plates/B14-two-cell-holder.3mf) or [three-cell plate](../print/h2s/plates/B16-three-cell-holder.3mf). Select **Battery holder** in the viewer to see the catches and contact ends with the top raised.

Print a matched set. The [removable clips](../quick-release/README.md) and [screw-fastened version](../compact.md) remain available. This version trades replaceable clips and other panel headings for built-in tabs. A broken tab means replacing the part it belongs to.

## Changing the tilt

Choose 15°, 25° or 45° in the viewer. The full sets and standalone GLBs use 25°. Change only the pair of risers for a different angle. The tilt direction stays away from the bridge. The two risers must match.

[H2S riser pairs](../../../archive/sensor/integral/Integral-risers-H2S.3mf) has one angle per plate. When using a different pair for a new build, remove both 25° beams from plate 2 of the full set and keep its carrier.

| Plate | STL to print twice | ASA for pair | Time |
|---|---|---|---|
| 1 | [15°](stl/beam-15.stl) | 66.3 g | 4 h |
| 2 | [25°](stl/beam.stl) | 73.8 g | 4 h 23 min |
| 3 | [45°](stl/beam-45.stl) | 89.6 g | 5 h 16 min |

## H2S print projects

**First trial** · [Lid and panel rail samples](../../../archive/sensor/integral/Integral-fit-H2S.3mf) · estimated 47.7 g ASA and 2 h 51 min

The four samples are cut from the actual mating parts. Remove brim material and check the gaps around both tongues before flexing. Seat the lid sample on the rim with a short piece of 4 mm OD, 2 mm ID silicone tubing. Squeeze the lid against the rim while unloading the catch. Pull the ridged edge outward and lift. On the second pair, pull the centre of the rail spring away from the frame, slide the two together and release it into the pocket. Confirm the shoulder blocks sliding and that the tongue returns fully. Stop if the plastic cracks, whitens, binds or stays bent.

**Shoe trial** · [Two identical shoes](../../../archive/sensor/integral/Integral-shoes-H2S.3mf) · estimated 53.3 g ASA and 3 h 14 min. Keep the first base for this test. Verify both catches independently by holding one tab clear and gently trying to reverse the slide. Repeat for the other tab. Both must return on their own.

**Complete projects** · Open one 3MF as a project in Bambu Studio. Each contains three plates and 14 pieces. Slice the plates with your selected spool. [Per-plate estimates](../../../archive/sensor/integral/estimates.csv)

| Project | Holder | Estimated ASA | Print time |
|---|---|---|---|
| [B14](../../../archive/sensor/integral/Integral-B14-H2S.3mf) | Two cells | 805.3 g | 42 h 27 min |
| [B16](../../../archive/sensor/integral/Integral-B16-H2S.3mf) | Three cells | 811.0 g | 42 h 52 min |

The [optional B16 vibration pod](../print/h2s/plates/B16-A2-pod.3mf) is a separate print.

| Plate | Print once |
|---|---|
| 1 | 1 base with a blind front recess, 1 outline-logo lid face down, 2 identical end shoes |
| 2 | 1 carrier and 2 identical 25° risers on their broad faces |
| 3 | 1 upper frame, 2 identical edge rails, battery base and top, 2 tube joiners including one spare |

There are no left and right files. Turn the second [shoe](stl/shoe.stl) and second [rail](stl/rail.stl) 180° in their mounting planes. Stand the two [risers](stl/beam.stl) with their high ends towards the bridge. They are angled differently on the print bed to fit within the brim limits. The lower carrier and upper frame have different jobs and cannot be swapped.

Use the supplied orientations so the long flexures bend in the layer plane. The complete projects use a single ASA spool, 25% gyroid and supports disabled. Review the slice before printing, especially the tongue clearances, short pocket roofs and contact with the brim. The 3MF files are editable projects.

## Front and lid logos

Print the case in one colour. Both B14 and B16 take the same **separate clip-in tree**. The tree is optional and the recess is closed behind it. Use the new case and tree together. The router insert is larger.

![The clip-in tree on the outward face of the B16 case](front-logo.png)

### Test the fit first

Open [Integral-front-inlay-H2S.3mf](../../../archive/sensor/integral/Integral-front-inlay-H2S.3mf) as a project in Bambu Studio. Each plate uses one spool, with no supports or colour changes. The estimates include printer preparation.

| Plate | Part | ASA | Time |
|---|---|---|---|
| 1 | [Tree](stl/front-inlay.stl) in the contrasting colour | 0.9 g | 24 min |
| 2 | [Optional front-wall sample](stl/front-wall-test.stl) in the case colour | 8.1 g | 1 h 20 min |

1. Print the tree flat as supplied, seating face down, at 0.20 mm including the first layer. Let the plate cool. Flex the plate to release the tree and support the branches as you lift it.
2. Try the sample dry before printing the full box. Align the roots at the bottom. Press the broad root and round leaf ends into the pocket, then gently seat both outer leaves. Check that the face sits evenly and stays put on its own. Stop if a branch bends sharply or whitens.
3. Use a fresh insert for the final case if the sample grips tightly. For extra security, put a tiny dot of superglue behind the broad root before final seating. Keep glue off the catches. The intended retention is mechanical and still needs a physical test.

The 41.4 mm wide recess follows the wall draft. The insert is 1.2 mm thick, with 0.8 mm seated and 0.4 mm visible above the wall. The smaller tree has 0.4 mm wider strokes than a direct scale of the router artwork. Most edges have 0.05 mm clearance per side. Six short pads have 0.04 mm nominal interference. Two 1.08 mm wide lugs on the outer leaves sit behind lips in the pocket. The first layer starts clear of the pads. These features are sensitive to extrusion width and material shrinkage.

### Choose a lid

The complete projects include the **single-colour outline lid**. To print a two-colour lid with the same single-colour case, replace plate 1 with the [B14](../../../archive/sensor/integral/colour/Integral-B14-lid-H2S.3mf) or [B16](../../../archive/sensor/integral/colour/Integral-B16-lid-H2S.3mf) lid project. Print plates 2 and 3 from the matching complete project. Both lid options print face down. Only the contrasting lid logo uses a filament change, on the first layer. For a spare, use the [two-colour lid alone](../../../archive/sensor/integral/colour/Integral-lid-H2S.3mf).

## Bench assembly

1. Dry-fit the empty box first. Seat the tube in the 5.4 × 3.2 mm groove and keep the flat joiner parallel to the lid. Press the lid down evenly and check all six hooks have returned into their blind pockets. A light upward tug at each edge must not release any hook. Check around the full seal. The 0.05 mm nominal vertical play at the toe would leave about 0.75 mm tube squeeze in rigid parts. Real deflection is unknown.
2. Fit the shoes with the central tongues facing out. Draw both lower tabs away from the case. Engage both feet in the openings. Slide the antenna shoe towards the bridge and the service shoe away from it, through the 8.25 mm stroke. Let each leg catch behind its socket.
3. Draw both centre tongues out just enough to clear the sliding carrier. Slide it towards the bridge until it seats. Check both tongues enter the rectangular pockets.
4. Lift the lower tab on each riser and slide the feet into the deck from the open side. Release at the stops. Press the high-end tabs down while sliding the empty upper frame onto both heads. Release the tabs into their pockets. The captured faces of the dovetails bear uplift.
5. Fit a rail to each edge of the panel. Retract both rail tongues and slide the pair onto the frame together. Engage both catches. Keep the junction box and direct solar cable clear of the tracks. Allow cable slack for service at the underside gland.

Work on the bench with power isolated. To expose the lid, support the solar assembly, pull the centre tongue on each shoe and slide the carrier away from the bridge. Avoid pulling on the wiring. Pull both lower tabs on one shoe out together and reverse the slide. Repeat at the other end before releasing the lid. Squeeze locally and withdraw the lid hooks progressively, keeping the freed edge slightly raised. Check whether the hooks re-engage as you work around the perimeter. Verify finger access with real connectors and cable slack before installing electronics. Disconnect the lead internally and loosen the gland before complete panel separation.

## Seated clearances

Each measurement allows for motion along one direction with the mating part held still. These are nominal CAD limits before print variation, wear or load.

| Joint | Movement before contact |
|---|---|
| End shoe in the case | 0.20 mm towards release, 0.16 mm either way across the slot, 0.20 mm straight up |
| Carrier in shoes | 0.20 mm towards release, 0.30 mm up |
| Riser foot and head | 0.20 mm per side across the dovetails, 0.40 and 0.45 mm up respectively |
| Rail on frame | 0.25 mm up or down, 0.20 mm along the slide in either direction |
| Finished P105 in paired rails | 1.00 mm at each end, 0.95 mm on each side and 0.80 mm above for the nominal 223 × 148 × 3.6 mm panel |

The rail channel measures 225 × 149.9 × 4.4 mm. The larger 224 × 149 × 4.1 mm trial envelope clears both rails even when they move inward 0.25 mm each. Check the actual laminate and frame on the bench. The slot allows for size variation and does not preload the panel face. Try the slides after cooling, with brim and strings removed.

With the viewer's battery pads and Ø18.5 × 69 mm cell envelopes, the flat lid underside clears the cell tops by 3.8 mm on B14 and 5.0 mm on B16. Check the [battery holder contact preload](../../battery-holder/README.md) with the actual copper thickness and dummy cells.

## Verification and limits

The CAD tests check closed meshes, board outlines and post alignment, the closed seal, seated hardware clearances, rigid stops and sampled slide paths with the projecting teeth retracted. A separate estimate rotates and translates the free-ended teeth using a uniform cantilever approximation. The centre lugs are checked in straight translation under a symmetric pull. This tests for pocket binding. It cannot establish force, fatigue life, sealing pressure or wind resistance. The viewer omits internal wiring and uses illustrative component bodies.

Removing the corner columns freed 14.58 cm³ inside each case. The [shell simulation](../scripts/strength.py) compared the earlier four-hook columnless cases with commit `530106b` using the same 2 mm mesh spacing, 1,500 MPa isotropic modulus and idealised stud contact. Under 20 N downward plus 20 N outward applied at an equivalent 150 mm height, peak displacement increased from 0.2705 to 0.2874 mm on B14 and from 0.2773 to 0.2944 mm on B16. This coarse comparison omits print direction, clip preload and joint movement. Check the printed rim for flex and even gasket compression.

Test repeated assembly, retention after heating, vibration and uplift. Leak-test an empty case including the gasket joint. Keep this version off the bridge until the whole system has passed physical testing. No structural or ingress rating is claimed.

## Rebuild

Use the parent project's CAD Python environment, OpenSCAD, viewer dependencies and Bambu Studio Flatpak. From this folder run the following. Set OPENSCAD and PYTHON if needed. The viewer uses ../scripts/preview/node_modules or NODE_PATH.

```sh
python3 ../../battery-holder/scripts/build_two_part_cradle.py --cells 2
python3 ../../battery-holder/scripts/build_two_part_cradle.py --cells 3
sh render.sh
python3 verify.py
python3 preview.py
python3 trial.py
python3 plates.py
python3 risers.py
python3 inlay.py
python3 colours.py lid
python3 colours.py B14
python3 colours.py B16
```

The lid is generated in two passes. OpenSCAD produces the hooked lid blank and outline cutter. The mesh subtraction in engrave.py keeps the detailed logo out of the earlier solid operations. The branding.py script cuts the recess and catch reliefs in each case and splits the two-colour lid into registered volumes. The inlay.py script crops the wall sample from the B16 mesh and builds the two single-spool trial plates.
