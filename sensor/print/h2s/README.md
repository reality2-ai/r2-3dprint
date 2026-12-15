# MarikoNode 73 mm · Bambu Lab H2S · ASA

**Start with [fit-plate.3mf](fit-plate.3mf)** before printing the case. The eight
samples together take about 47 g and 3 h 16 min. Keep the actual connectors,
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
   The five JSON files are optional presets for reuse.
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
| Mariko Lid | Same as Parts with bridges at 154° and 30 mm/s |
| Mariko Track | 90 top layers for solid bolt stops on the four bases, track sample and RAK cage |
| Mariko Inlay | 6 top layers, no brim |

## Check the fits

- **Connectors and radar** — seat the M8 and antenna hexes, screw the mating
  plugs fully home and try the intact SEN0676 with its gasket and locknut.
- **Lower slide** — tap the receiver's blind Ø2.65 mm pilot M3. Check the
  key slides in, locks with an M3 × 18 and releases without force.
- **Upper slide** — tap the shoe and dovetail foot M3. Leave the deck sockets
  smooth. Align the ends, try lifting the parts apart, then check the M3 × 18
  side lock and M3 × 16 foot lock. Neither screw tip should bottom out.
  These samples omit the end stops. The individual projects let you reprint
  just the sample you need.
- **Bridge fit** — print [the track separately](compact-track-test.3mf)
  (21 g, 1 h 33 min). Check the 14.2 mm bridge for sag and try the
  real M10 head. Check the fit again on the full plate under clamp pressure.
- **Lid** — keep the logo face down in the supplied orientation. At layer 5
  (1 mm), the longest measured gap under a bridge stroke drops from 42 mm
  with the automatic angle to 29 mm with Mariko Lid. Check for sag in the
  0.8 mm recess before fitting the inlay. The tree geometry is unchanged.

## Print one case with the Voltaic P105

The four-entry, dual-antenna case with a 25° mount totals **about 770 g and
42 h 28 min** for ten separate prints. This excludes samples, logo, hardware
and failed prints. See [individual estimates](estimates.csv).

| Qty | Project | Notes |
| ---: | --- | --- |
| 1 | [Four-entry base](compact-four.3mf) | LoRa and Wi-Fi. Fit four WISKA EMT 16 LG membranes, piercing only those in use. |
| 1 | [Lid](compact-lid.3mf) | Logo face down. Use the 9.2 mm lid that keeps the case 73 mm tall. |
| 2 | [End shoe](compact-shoe.3mf) | Turn the second shoe 180° during assembly. |
| 1 | [Carrier](compact-carrier.3mf) | Ribs up. Leave the lock sockets smooth. |
| 2 | [25° spacer](compact-beam.3mf) | Or choose a matching pair of [15°](compact-beam-15.3mf) or [35°](compact-beam-35.3mf) spacers. |
| 1 | [P105 frame](compact-p105-frame.3mf) | Slide onto both spacers and retain with two M3 × 16 screws. |
| 2 | [Edge rail](compact-p105-rail.3mf) | The long rail fits straight across the H2S bed with a brim. |

Choose just one base. [Dual antenna with one entry](compact.3mf),
[LoRa with one entry](compact-lora.3mf) and [LoRa with four entries](compact-lora-four.3mf)
are alternatives. The single-entry bases leave three spare positions solid.

For a contrasting tree, try the [root sample](logo-root-fit.3mf) before
printing the [inlay](logo-inlay.3mf) on a separate spool. Point the roots
towards the bridge plate. For an existing RAK box, the [removable cage](rak-cage.3mf)
and [standalone angle mount](rak-angle.3mf) are separate alternatives.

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
  before installing electronics. Use the actual membranes, fittings and cables.

Bambu Studio 2.9.2.62 completed all 26 slices with no plate warnings. The
command-line log included graphics preview errors, some internal infill
diagnostics and a T65535 message at the stock H2S unload sequence. Check
Preview on your installation. The projects contain no pre-sliced G-code.

The digital checks establish neither an IP rating nor a load rating. Verify
sealing, solar retention, clamp stiffness and vibration transfer on the bench
before considering installation on a bridge.
