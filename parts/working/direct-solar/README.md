# Five-piece solar mount · H2S bench trial

[Open the Bambu Studio project](Five-piece-solar-H2S.3mf) · [Offline 3D viewer](Five-piece-solar.html) · [Plate 1 joint](joint.png) · [Assembly](fitted.png) · [Exploded](exploded.png)

This trial fits the current clipped B14 and B16 cases. Two forked holders, a common base and two edge rails make up the five structural pieces. Two identical printed split pins secure the base. The case, lid, antenna brace and both sets of panel rails retain their current geometry.

## Start with plate 1

Open **Five-piece-solar-H2S.3mf** as a project. Use a 0.4 mm nozzle, 0.20 mm Standard, ASA and textured PEI. Keep the supplied orientations, brim and supports-off setting. Slice and review the chosen plate before printing.

Plate 1 reproduces the upper joint of the tall 25° sideways holder. Remove brims and check the pin slot and bores for strands. In the viewer select **Plate 1 joint**, then **Aligned** and **Locked**. Lower both lugs into the fork until the shoulders seat. Orient the pin with its broad flat face parallel to the panel. Push it through until both tips spring out. Check that the head and tips retain it, the parts sit firmly together and both tips squeeze in to release. Stop if a finger cracks, the tips stay compressed, or the joint rocks excessively. Check the other angles on the bench before field use.

## Choose the build

Use **2**, **one plate from 3–8**, then **9 or 10**. For example, a 25° outward P105 uses 2, 5 and 9. Skip the rail plate if you already have the current rails. The earlier lower deck, keys, risers, upper frame and keeper clips are omitted. Keep the existing case and lid clips. Only replace the solar assembly.

| Plate | Contents | ASA | Estimated time |
|---:|---|---:|---:|
| 1 | Optional test joint and pin | 18.9 g | 1 h 17 min |
| 2 | Common base and two pins | 65.8 g | 2 h 59 min |
| 3 | Outward 15° | 63.3 g | 3 h 08 min |
| 4 | Sideways 15° | 63.3 g | 3 h 13 min |
| 5 | Outward 25° | 69.1 g | 3 h 22 min |
| 6 | Sideways 25° | 69.9 g | 3 h 30 min |
| 7 | Outward 45° | 80.4 g | 3 h 44 min |
| 8 | Sideways 45° | 87.1 g | 4 h 19 min |
| 9 | Voltaic P105 rails | 75.5 g | 3 h 28 min |
| 10 | DFRobot FIT0600 rails | 93.2 g | 4 h 22 min |

## Assemble off the bridge

1. Slide the two holders into the original case sockets. Check both catches on each side. For outward tilt, put the matching ends on the antenna and USB sides. For sideways tilt, put the short holder on the downhill side. Swap sides and turn both holders 180° around vertical to reverse the slope.
2. Lower the empty base perpendicular to its own face. Its two lugs on each side should drop between the three fingers. The long axis for pin insertion runs from the bridge side towards the tree logo. Allow space behind the case for insertion and withdrawal.
3. Install both pins as in the test joint. Slide the panel and rails on from the front. Fit the antenna brace between the original posts. Check that the panel lead has room to move aside for lid removal.
4. To remove the lid, park the lead clear, remove the lid clips, lift 8 mm and slide towards the tree logo. To dismantle the solar assembly, remove the panel and rails, squeeze each pin's tips and pull by its wide head.

## Checks and limits

These are Bambu Studio 2.9.2 slicing estimates. All ten plates sliced with no support paths or plate warnings. The oriented holders have a flat outer face from the case posts to the forks. The 15° and 25° sideways bores have 45° shoulders and a short bridge. The pins have a nominal 0.25 mm running clearance per face. Printer shrinkage, droop in the small bridges, retention, fatigue and wind resistance still need physical testing. No load rating is implied.

Run with the existing sensor Python environment, using this folder as the working directory.

- `python -B study.py` checks both cases, lid and clip access, both panel envelopes, antennas and brace, lead positions and joint capture for nine poses. The DFRobot sheet is a size reference. The lead routes represent the P105.
- `python -B motion.py` checks rail capture and travel, then samples B16 holder entry, base seating, pin access and retention off the bridge. Finger compression is prescribed. The original lower latches are held clear.
- `python -B print_trial.py` builds the trial project, checks meshes and profile settings, slices all plates using the Bambu Studio Flatpak and checks the three pin slots and retaining tips in the toolpaths.
- `python -B preview.py` rebuilds the offline viewer. Requires esbuild and Three.js.
