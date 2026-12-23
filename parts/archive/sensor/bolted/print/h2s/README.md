# Bolted MarikoNode and RAK · Bambu Lab H2S · ASA

**Printing the clipped B14 or B16?** Use the [combined H2S project](../../../../../../sensor/MarikoNode-H2S.3mf) and [plate guide](../../../../../current/sensor/keyed/#one-h2s-project).

**Grouped projects** · [B14](plates/MarikoNode-B14-H2S.3mf) or [B16](plates/MarikoNode-B16-H2S.3mf) prints a complete case and P105 mount in three plates. Plate 03 includes a two-cell holder for B14 or a three-cell holder for B16. Both print two flat seal joiners. See [plate contents and alternatives](../../../../../current/sensor/print/h2s/plates/) for 15°, 25° and 45° tilts and reprints.

## Individual projects

**B14** · Print [base-b14.3mf](r16/base-b14.3mf) with the shared lid. USB-C and LoRa stay open, Wi-Fi and RJ45 are solid. Allow about 268 g and 13 h 38 min for the base. [Harness and retrofit notes](../../../../../current/sensor/b14-inserts.md).

**Current B16E2 R16 case** · [Test the side ports](r16/compact-port-test.3mf) first. Use the [single solar entry base](r16/compact.3mf) or [four open entries](r16/compact-four.3mf) and the shared lid. See [assembly checks](../../../../../current/sensor/r16.md). The fit plate includes the current USB-C and RJ45 socket sample.

## Single-colour outline lid

For all three plates with the outline lid on plate 01, open [B14 outline](plates/MarikoNode-B14-H2S-outline.3mf) or [B16 outline](plates/MarikoNode-B16-H2S-outline.3mf). Only the lid differs from the original projects.

For just the lid, open [compact-lid-outline.3mf](compact-lid-outline.3mf) as a project for B14 or B16.
The [STL](../../../../../current/sensor/stl/case/lid-outline.stl) also sits logo down. The 0.8 mm wide
groove traces both contours of the Mariko tree. It is 0.4 mm deep, leaving
2.8 mm of plastic behind it. Use one spool, a 0.4 mm nozzle and 0.20 mm layers.
Leave supports off. The H2S estimate is 68.4 g and 3 h 51 min.
See the [single-colour render](../../../../../current/sensor/images/lid-outline.png).

## Two-colour lid in one print

Open [compact-lid-two-colour.3mf](r16/compact-lid-two-colour.3mf) **as a project**.
Map filament 1 to green ASA and 2 to white ASA. If your spool colours differ,
update them and check the flushing volume. Print face down on textured PEI.
Keep the 0.20 mm first layer. The tree and removable brim print first, then
the white lid starts on the same layer. All subsequent layers are white.
In Preview check for **one filament change**, a clear prime tower and no
supports. The H2S slice estimates 3 h 47 min, 1.61 g green and 67.05 g white.
Opacity and colour carryover depend on the actual spools.

The flush version needs no separate inlay. For another slicer, load the
[tree](../../../../../current/sensor/stl/case/lid-tree.stl) and
[body](../../../../../current/sensor/stl/case/lid-body.stl) together as one object
with two parts. Preserve the shared origin and assign colours manually.
These files only match each other. The recessed lid below takes the
original router insert.

To regenerate, run `python3 sensor/scripts/colour_lid.py` from the `parts/current` directory with OpenSCAD and the Bambu Studio Flatpak installed. Use `--check-only`
to re-slice the existing project and check the tool sequence.

## R16 fit samples and shared accessories

**Start with [fit-plate.3mf](fit-plate.3mf)** before printing the case. The nine
samples together take about 55 g and 3 h 46 min. Keep the actual connectors,
radar, M3 screws and a tap handy. These are bench prototypes.

## Set up the first print

1. Use a 0.4 mm nozzle, clean textured PEI plate and a single spool of white
   Polymaker PolyLite ASA. Check the spool label. [Polymaker](https://polymaker.com/product/polylite-asa/)
   specifies 70 °C for 6 hours when drying is needed. Use a dryer and spool
   rated for the temperature. Provide source extraction and good room
   ventilation following [NIOSH guidance](https://www.cdc.gov/niosh/bulletin/2018/3d-printing.html).
2. Open the 3MF **as a project** in Bambu Studio. Keep the embedded printer,
   material and process settings. Check the actual filament assignment.
   Calibrate flow rate and flow dynamics for your spool. Start at 100% scale.
   The JSON files are optional presets for reuse.
3. Slice again and inspect Preview, especially bridges, blind holes and
   narrow lips. Allow the parts to cool fully before removing brims and
   measuring. Check for lifted corners and layers pulling apart.

| Setting | Starting value |
| --- | --- |
| Nozzle | 260 °C first layer, then 255 °C |
| Textured PEI / chamber | 90 °C / 60 °C |
| Flow limit / cooling | 9 mm³/s, normal fan off, 25% on overhangs |
| All four processes | 0.20 mm layers, 5 Arachne walls, 6 bottom layers, 25% gyroid, supports off |
| Mariko Parts | 6 top layers, 8 mm outer brim, 0.15 mm gap |
| Mariko Outline | Same as Parts with bridges at 17° and 30 mm/s |
| Mariko Lid | Same as Parts with bridges at 154° and 30 mm/s |
| Mariko Track | 90 top layers for solid stops, automatic bridge direction and 30 mm/s bridges on the bases, track sample and RAK cage |
| Mariko Inlay | 6 top layers, no brim |

## Check the fits

For the side openings and bolt stop, start with [Track and ports](plates/Track-and-ports.3mf)
(36.9 g, 2 h 27 min). The larger nine-piece fit plate omits the tall track.
The antenna relief now slopes at 45°. Automatic tree supports cleared the
antenna sample in Studio, but still reached the flat stop and the USB-C/RJ45
sample. The supplied ASA projects leave supports off for the trial.
Check the cooled openings with the actual fittings. Keep the seals and flats
intact. If a crown droops enough to obstruct a fitting or a bolt cannot sit
flat, repeat the sample with local support under that area before printing a case.


- **PG7 gland** — [test strip alone](compact-gland-test.3mf) takes 43 min
  and 7.5 g. Try the Jaycar HP0720 in the middle Ø12.8 mm hole first.
  Compare Ø12.4 and Ø13.2 mm. Check the washer outside and full locknut
  engagement inside on the 2 mm seat. Confirm the cable is round and
  3–6.5 mm in diameter. Leak-test with the real cable before fitting electronics.
- **Connectors and radar** — check the round USB-C bore and RJ45 flat, try both antenna nut positions, fit the mating
  plugs fully home and try the intact SEN0676 with its gasket and locknut.
- **Lower slide** — tap the receiver's blind Ø2.65 mm pilot M3. Check the
  key slides in, locks with an M3 × 16 and releases without force.
- **Upper slide** — the [12.4 mm foot alone](compact-joint-foot.3mf) takes
  about 33 min and 3.4 g. Slide it through both existing carrier tracks
  before printing full risers. Tap the shoe and dovetail foot M3. Leave the deck sockets
  smooth. Align the ends, try lifting the parts apart, then check the M3 × 16
  side lock and M3 × 16 foot lock. Neither screw tip should bottom out.
  These samples omit the end stops. The individual projects let you reprint
  just the sample you need.
- **Bridge fit** — print [the track separately](../../../../../current/sensor/print/h2s/compact-track-test.3mf)
  (21.3 g, 1 h 33 min). The 60° shoulders leave an 11.6 mm flat over
  a 16 mm across-flats M10 head. Fit with a flat facing up. Check the
  2.4 mm retaining lip clears the shank and captures the top of the head. Check both
  shoulders for rubbing and the centre for sag. Check the fit again on the full plate under clamp pressure.
- **Lid** — keep the logo face down in the supplied orientation. At layer 5
  (1 mm), the longest measured gap under a bridge stroke drops from 42 mm
  with the automatic angle to 29 mm with Mariko Lid. Check for sag in the
  0.8 mm recess before fitting the inlay. The tree geometry is unchanged.

## Print one case with the Voltaic P105

Allow 12 M3 × 10 socket caps (eight lid, four PCB) and ten M3 × 16 for
the whole solar mount. Check head clearance on the assembled PCB.
Use the shoes with two head recesses and the frame marked M3x16.
For the RAK cage marked M3x16, use eight M3 × 16 from below and check
the actual inserts. The separate angle bracket uses different hardware.

The single-entry, dual-antenna case with a 25° mount totals **about 770 g and
42 h 31 min** for ten separate prints. This excludes samples, logo, hardware
and failed prints. See [individual estimates](estimates.csv).

| Qty | Project | Notes |
| ---: | --- | --- |
| 1 | [Standard base](r16/compact.3mf) | LoRa and Wi-Fi. Fit one HP0720 for solar and leave the spare pads solid. |
| 1 | [Lid](compact-lid.3mf) | Logo face down. Use the 9.2 mm lid that keeps the case 73 mm tall. |
| 2 | [End shoe](compact-shoe.3mf) | Turn the second shoe 180° during assembly. |
| 1 | [Carrier](compact-carrier.3mf) | Ribs up. Leave the lock sockets smooth. |
| 2 | [25° spacer](compact-beam.3mf) | Or choose a matching pair of [15°](compact-beam-15.3mf) or [45°](compact-beam-45.3mf) spacers. |
| 1 | [P105 frame](compact-p105-frame.3mf) | Slide onto both spacers and retain with two M3 × 16 screws. |
| 2 | [Edge rail](compact-p105-rail.3mf) | The long rail fits straight across the H2S bed with a brim. |

Choose just one base. The standard base leaves three spare positions solid.
For the [four-entry base](r16/compact-four.3mf), seal all unused openings with blanking plugs.

For a contrasting tree, try the [root sample](logo-root-fit.3mf) before
printing the [inlay](logo-inlay.3mf) on a separate spool. Point the roots
towards the bridge plate. For an existing RAK box, the [removable cage](../../../../../current/sensor/print/h2s/rak-cage.3mf)
and [standalone angle mount](../../../../../current/sensor/print/h2s/rak-angle.3mf) are separate alternatives.

## Thin walls and field checks

This is a local review of the areas of concern after the JLCPCB warnings.
It uses CAD sections, sampled wall thickness and sliced paths. JLCPCB has
not reassessed the revised parts.

- The H2S spacers have 2 mm of material behind the upper blind pilots,
  up from 0.5 mm. The carrier has 1.5 mm under its six vertical lock sockets,
  up from 1 mm, leaving 0.5 mm nominal clearance for the M3 × 16 tips.
  The joint samples match. Use these projects together. The original A1 mini
  STLs retain the earlier webs.
- The narrowest outer returns beside the lid screw pockets are about 0.6 mm
  wide, outside the gasket. They print as a single widened line. Inspect
  for gaps or damage at the four midpoints. The inner gasket land is 1 mm.
- At 0.20 mm, 90 top layers removed sparse infill from the inspected regions
  above both upper bolt heads. This adds about 6 g to the four-entry base
  compared with 60 layers. Check both 10 mm roofs in Preview.
- Tap the eight blind lid pilots M3 within the 7.5 mm depth. Fit 4 mm hollow
  gasket tube and eight M3 × 10 screws from below. Keep the external drains
  clear. Check for uniform compression. Spray-test with dry paper inside
  before installing electronics. Use the actual glands, fittings and cables.

Bambu Studio reported no plate warnings for the R16 bases, service sample or fit plate. The
command-line log included graphics preview errors, some internal infill
diagnostics and a T65535 message at the stock H2S unload sequence. Check
Preview on your installation. The projects contain no pre-sliced G-code.

The digital checks establish neither an IP rating nor a load rating. Verify
sealing, solar retention, clamp stiffness and vibration transfer on the bench
before considering installation on a bridge.
