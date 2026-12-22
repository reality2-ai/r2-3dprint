# Retrofits for an existing clipped case

[Flush tree fit sample for H2S](Flush-tree-fit-H2S.3mf) · [How to fit the tree on a new case](../#flush-front-tree). This plate checks the new pocket before a full print. It does not change an already printed shell.

The [combined printer projects](../../../../../) include the antenna clip and optional cable guide on the white clips plate. The split mount uses the A1 mini tall sides plate or [archived H2S](../../../../archive/sensor/keyed/MarikoNode-split-rails-H2S.3mf) plate 4.

The [H2S project](../#one-h2s-project) covers both panels. Use the new upright pair with its one-piece cradle. The carrier and keys below belong to the earlier split mount. The [antenna brace](#clip-on-antenna-brace) and [cable guide](#clip-on-cable-guide) can also be reprinted individually. These replacements fit the keyed mount with four removable keys.

| What you already have | Open in Bambu Studio | What to replace |
|---|---|---|
| Short sides that obstruct the lid | [Keyed-tall-sides-H2S.3mf](Keyed-tall-sides-H2S.3mf) | Print the one plate and replace both sides. [Lid removal](../#remove-the-lid-with-the-solar-kit-attached) |
| An outward-only carrier and frame | [Keyed-upgrade-H2S.3mf](Keyed-upgrade-H2S.3mf) | Print both plates for the carrier, upper frame and two longer keepers. [Tilt directions](../#one-pair-of-risers-for-three-directions) |

Keep the existing four keys, panel rails and flat-printed risers. To change the tilt angle, select plate 6, 7 or 8 in the archived split-mount H2S project.

Run `python3 plates.py --mount` and `python3 direction_plates.py` from `sensor/keyed` to regenerate these projects. Those commands also regenerate the corresponding standalone archive plates.

## Clip-on antenna brace

**Match the clip to the shell.** The flush antenna seats move the whip centres 1.45 mm closer to the case. Use the current clip with the current shell. Keep the previous clip for a shell with raised collars. If you need to reprint that clip, the earlier H2S plate is in commit `378dc72`. Both use the same tall sides.

[See B16 fitted](../../view/MarikoNode-73.html#ClippedAntenna) · [See B14 fitted](../../view/MarikoNode-73.html#ClippedB14Antenna) · [Offline cutaway](../Keyed.html#antenna)

Select **Show cutaway** to see the two hooks behind the uprights. Switch between B14 and B16 to check the antenna positions.

For both sides and the clip together, use [the three-piece upgrade](Antenna-clip-and-tall-sides-H2S.3mf). For the clip alone, open [Antenna-clip-H2S.3mf](Antenna-clip-H2S.3mf) as a Bambu Studio project. Print one per case. Print flat in ASA on the H2S with a 0.4 mm nozzle, 0.20 mm Standard and supports off. For a new build the combined H2S project includes the brace on white plate 3. The A1 mini project includes it on plate 4.

**If the earlier brace rattles, reprint just the clip.** Keep both tall sides. The revised mount is 4.6 mm thick through the 5 mm opening. The two arms are about 3.1 mm wide. Their sloping shoulders press the outer pads against the posts, with about 0.48 mm of inward spring deflection per side in the nominal model. The antenna jaws remain 4 mm thick. Check for two seated hooks and no rocking before adding the antennas. If it takes excessive force, check the brim and post openings first.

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

For the guide alone, open [Cable-clip-H2S.3mf](Cable-clip-H2S.3mf) in Bambu Studio. Print **one** for either board, flat in ASA with a 0.4 mm nozzle, 0.2 mm layers and supports off. The [STL](../stl/cable-clip.stl) is also available. Keep both existing tall sides and both angled risers. The two sides are identical, one fitted a half-turn around from the other. The clips hook behind the posts without drilling, trimming or replacing anything.

| B14 · solar only | B16 · solar and A3 vibration sensor |
|---|---|
| [![B14 with the large jaw empty](cable-B14.png)](route-B14.png) | [![B16 with both cables seated](cable-B16.png)](route-B16.png) |
| [Full B14 route](route-B14.png) | [Full B16 route](route-B16.png) |

**Check reach first.** The yellow guide sits at the USB end, opposite the antenna brace. In the P105 model the orange solar lead needs about 620–685 mm from the panel junction to the case floor, plus the internal run to the terminals. The blue B16 lead uses about 549 mm of exposed cable between the two plug boots, before extra slack or terminations. These are example paths, not cut lengths. Keep the direct route for either lead if it is too short, too stiff or would hang in front of the radar. Either jaw can stay empty.

1. Turn the printed guide over with the smaller jaw towards the tree logo. Slide the two central hooks between the posts at the USB end until both catch. Check that the outer pads sit against the posts.
2. Press the cable jackets in sideways through the rounded mouths. The small jaw is for a 3.2 mm solar lead and the large one for a 5.8 mm sensor lead. Leave the plugs assembled. Stop if a jaw stays spread or marks the jacket.
3. Leave a drip loop and slack at the fittings. The glands and plug must take the strain. Keep the wire clear of the radar, lid clips and locking pin. Release the cable from the guide before changing tilt or disconnecting the pod.
4. To remove the guide, unload the jaws, squeeze the inner hook tips together and pull the guide straight out.

Run `python3 cable_clip.py` from `sensor/keyed` to rebuild the test print. The CAD checks cover nominal seating and imposed jaw spread, lid withdrawal and P105 routing in all three directions at 15°, 25° and 45°. Check the actual cable diameter, bend limit and length on the bench. Retention, fatigue and wind loads still need physical testing.

## B12 and B14 plug pocket

The main H2S and A1 mini projects include the pocket on the fixed base. For a fit sample or a base-only reprint, open [B12-B14-USB-holder-H2S.3mf](B12-B14-USB-holder-H2S.3mf). Plate 1 checks the internal plug fit. Plate 2 replaces only the two-cell base. Keep the standard top. See [orientation and installation](../../../battery-holder/#b12-and-b14--two-cell-base-with-usb-plug-pocket) and the [interactive preview](../../../battery-holder/images/USB-holder.html).

## USB-C retrofit

Open [GA8005-USB-fit-H2S.3mf](GA8005-USB-fit-H2S.3mf) for a small ASA trial.
The upright wall sample has the new round 11.4 mm hole through 2.7 mm of
plastic. Check that the plug and thread pass through and that the flange seats.

For a **previously printed 15.85 mm D hole**, use the stepped reducer and
round backing washer. Feed the lead through, seat the reducer outside with
its flat towards the centre of the case, and put the washer under the nut
inside. Check both faces seat fully and sufficient thread remains. The
printed stack takes 5.5 mm before the tether and seals. Test dry first.
Seal the groove under the outer flange and the socket joint separately.
Leak-test the empty case. Omit both pieces on new shells.

The [ePartners GA8005-1](https://epartners.co.nz/products/usb-socket-with-lead-type-c-waterproof) has a four-pin PH 2.0 lead.
Check the harness separately. Physical fit and sealing need confirmation.
