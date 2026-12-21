# Retrofits for an existing clipped case

Use the [combined printer projects](../../../../../) first. The H2S project has the antenna clip on plate 13, cable guide on 14, tall sides with the antenna clip on 15 and sides alone on 16. The A1 mini uses plate 5 for both sides, 16 for the antenna clip and 17 for the cable guide.

The [H2S project](../#one-h2s-project) covers both panels. It already includes the taller sides and three-way tilt. The [antenna brace](#clip-on-antenna-brace) and [cable guide](#clip-on-cable-guide) are separate test prints. These replacements fit the keyed mount with four removable keys.

| What you already have | Open in Bambu Studio | What to replace |
|---|---|---|
| Short sides that obstruct the lid | [Keyed-tall-sides-H2S.3mf](Keyed-tall-sides-H2S.3mf) | Print the one plate and replace both sides. [Lid removal](../#remove-the-lid-with-the-solar-kit-attached) |
| An outward-only carrier and frame | [Keyed-upgrade-H2S.3mf](Keyed-upgrade-H2S.3mf) | Print both plates for the carrier, upper frame and two longer keepers. [Tilt directions](../#one-pair-of-risers-for-three-directions) |

Keep the existing four keys, panel rails and flat-printed risers. To change the tilt angle, select plate 6, 7 or 8 in the combined project.

Run `python3 plates.py --mount` and `python3 direction_plates.py` from `sensor/keyed` to regenerate these projects. Those commands also regenerate the corresponding standalone archive plates.

## Clip-on antenna brace

[See B16 fitted](../../view/MarikoNode-73.html#ClippedAntenna) · [See B14 fitted](../../view/MarikoNode-73.html#ClippedB14Antenna) · [Offline cutaway](../Keyed.html#antenna)

Select **Show cutaway** to see the two hooks behind the uprights. Switch between B14 and B16 to check the antenna positions.

For both sides and the clip together, use [the three-piece upgrade](Antenna-clip-and-tall-sides-H2S.3mf). For the clip alone, open [Antenna-clip-H2S.3mf](Antenna-clip-H2S.3mf) as a Bambu Studio project. Print one per case. The 4 mm thick brace prints flat in ASA on the H2S with a 0.4 mm nozzle, 0.20 mm Standard and supports off. The estimate is 2.2 g and 26 minutes. This is a separate fit trial for the **taller clipped sides** on the current mount. The combined project already has those sides on plate 4.

| Fitted to B16 | Cut through the uprights |
|---|---|
| ![Gold brace fitted just under the solar carrier](antenna-fitted.png) | ![Two hooks behind the uprights and open cradles around both shafts](antenna-section.png) |

The CAD assumes approximately **14 mm diameter** where each shaft passes through the jaws, about 34 mm above the centre of the hinge. The nominal seats are 14.3 mm with a 12.1 mm opening. Measure the real shafts there. Smaller shafts may move around or escape, and forcing larger ones risks damaging the antenna or the clip. To adapt the fit, change `lora_d` and `wifi_d` in [OpenSCAD](../antenna_clip.scad) and export a new [STL](../stl/antenna-clip.stl). Scaling the entire part also moves the hooks.

1. Trim the brim around the hooks and jaws. Fold the antennas out of the way. If the panel tilts towards the antennas, finish sliding on the frame first.
2. Turn the print over so the flat bed face points up. Point the jaws away from the case. The cradle nearer the tree logo takes LoRa. The bridge-side cradle stays empty on B14.
3. Push the two narrow arms between the solar uprights just below the carrier. Both hooks should catch behind the posts and the two pads should sit against the outer faces. Gently pull back to check both catches.
4. Support each hinge and guide the shaft sideways through the open jaws. Stop if it takes excessive force, shifts the socket or leaves the arms spread. Check lid access before field use.
5. To remove, release the antennas first, squeeze the two hook tips towards the centre and slide the brace outwards.

Run `python3 antenna_clip.py` from `sensor/keyed` to regenerate the nominal STL and slice the test project. The [checks](../antenna_clip.py) use simplified antenna envelopes and imposed spring motion. Physical retention, hand access, print tolerances, fatigue and wind loads still need testing.

## Clip-on cable guide

Open [Cable-clip-H2S.3mf](Cable-clip-H2S.3mf) in Bambu Studio. Print **one** for either board, flat in ASA with a 0.4 mm nozzle, 0.2 mm layers and supports off. The [STL](../stl/cable-clip.stl) is also available. Keep both existing tall sides and both angled risers. Plate 4 already prints two identical sides, one fitted a half-turn around from the other. The clips hook behind the posts without drilling, trimming or replacing anything.

| B14 · solar only | B16 · solar and A2 vibration sensor |
|---|---|
| [![B14 with the large jaw empty](cable-B14.png)](route-B14.png) | [![B16 with both cables seated](cable-B16.png)](route-B16.png) |
| [Full B14 route](route-B14.png) | [Full B16 route](route-B16.png) |

**Check reach first.** The yellow guide sits at the USB end, opposite the antenna brace. In the P105 model the orange solar lead needs about 620–685 mm from the panel junction to the case floor, plus the internal run to the terminals. The blue B16 lead uses about 522 mm of exposed cable between the plug boot and the A2 pod tail, before extra slack or terminations. These are example paths, not cut lengths. Keep the direct route for either lead if it is too short, too stiff or would hang in front of the radar. Either jaw can stay empty.

1. Turn the printed guide over with the smaller jaw towards the tree logo. Slide the two central hooks between the posts at the USB end until both catch. Check that the outer pads sit against the posts.
2. Press the cable jackets in sideways through the rounded mouths. The small jaw is for a 3.2 mm solar lead and the large one for a 5.8 mm sensor lead. Leave the plugs assembled. Stop if a jaw stays spread or marks the jacket.
3. Leave a drip loop and slack at the fittings. The glands and plug must take the strain. Keep the wire clear of the radar, lid clips and locking pin. Release the cable from the guide before changing tilt or disconnecting the pod.
4. To remove the guide, unload the jaws, squeeze the inner hook tips together and pull the guide straight out.

Run `python3 cable_clip.py` from `sensor/keyed` to rebuild the test print. The CAD checks cover nominal seating and imposed jaw spread, lid withdrawal and P105 routing in all three directions at 15°, 25° and 45°. Check the actual cable diameter, bend limit and length on the bench. Retention, fatigue and wind loads still need physical testing.
