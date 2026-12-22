# Tree solar mount · clipped B14 and B16 · H2S

[H2S project](../../../../MarikoNode-H2S.3mf) · [Offline viewer](Tree-solar.html) · [Load check](loads.md)

The one-piece cradle carries the panel edges and joins both uprights. Use two identical printed transverse pins at the forks and one short split clip behind the panel. No separate deck, upper carrier or edge rails are needed. The [split mount](../keyed/#split-mount-reference) remains available for the A1 mini and earlier builds.

## Print

Open **MarikoNode-H2S.3mf** as a Bambu Studio project. Use 0.4 mm nozzle, Standard 0.20 mm, ASA, textured PEI and the supplied brim. Retain the flat orientations and the included height ranges. The curved lips require finer layers. Plates 14 and 15 use 0.08 mm layers from Z42 to Z47.6 mm on the cradles. Both samples on plate 13 use the same settings from Z12 to Z17.6 mm. Check these bands in the layer height preview if changing the project or slicer. Both long pins and the shorter panel clip are included on the chosen cradle plate. All eighteen plates sliced with supports off in Bambu Studio 2.9.2.

| Plate | Parts | ASA | Estimated time |
|---:|---|---:|---:|
| 4 | Outward 15° tall, front or rear exit | 55.7 g | 2 h 55 min |
| 5 | Sideways 15° pair | 49.8 g | 2 h 46 min |
| 6 | Outward 25° tall, front or rear exit | 65.2 g | 3 h 17 min |
| 7 | Sideways 25° pair | 58.7 g | 3 h 07 min |
| 8 | Outward 45° tall, front or rear exit | 84.1 g | 4 h 01 min |
| 9 | Sideways 45° low pair | 68.9 g | 3 h 40 min |
| 10 | Outward 45° low, rear exit | 71.9 g | 3 h 32 min |
| 11 | Outward 15° low, rear exit | 46.1 g | 2 h 32 min |
| 12 | Outward 25° low, rear exit | 53.9 g | 2 h 49 min |
| 13 | Optional P105 and FIT0600 channel tests | 17.2 g | 1 h 19 min |
| 14 | Voltaic P105 cradle, two pins and stop | 128.2 g | 5 h 46 min |
| 15 | DFRobot FIT0600 cradle, two pins and stop | 142.2 g | 6 h 24 min |
| 16 | Optional fork, pin and mating lug test | 17.8 g | 1 h 15 min |

For a complete build, print the [shell and lid](../../../../) first. Add **14 or 15** and one plate from **4–12**. Plate 16 checks the fork, pin and cradle pocket. It does not test panel entry or establish a safe load.

## Check the upright joint

The arched joint is standard on the P105 and FIT0600 cradles and on the plate 16 test piece. Open [the roof section](Tree-solar.html#joint) to see how the middle finger sits under the cradle. Two 45° slopes reduce the flat span from 16.5 to 3.7 mm. The nominal gap between each slope and the curved shoulder is about 0.27 mm. The roof clears the top of the middle finger, so check for rocking as well as pin fit.

Plate 16 prints a section taken directly from the P105 cradle with the lugs down, as on plates 14 and 15. Keep the supplied orientation and supports off. After cooling, check the roof for droop and loose strands. The middle finger should seat fully and the pin should slide through all five holes until both tips spring out. The existing uprights and pins are unchanged.

The H2S slice check covers three pin bores on each of the 18 uprights. In the supplied orientations, the roofs bridge across the short dimension. These are the nominal flat widths in the CAD.

| Upright pair | 15° | 25° | 45° |
|---|---:|---:|---:|
| Outward, low or tall | 4.50 mm | 4.50 mm | 4.50 mm |
| Sideways, either direction | 4.01 mm | 3.53 mm | 2.26 mm |

The four cradle bores have 5.10 mm flats on both panels. The two arched pockets per cradle share the 3.70 mm flat. Verify the actual part in ASA before relying on the fit.

## Check the curved channels

Select [Rail fit](Tree-solar.html#rail) to inspect the current arc. Select **Previous** for the earlier shallow lip or **Overlay** to see the added material in orange. Plate 13 contains two 24 mm long samples. The P105 sample is on the left and the FIT0600 sample is on the right as arranged in Studio. Print the one you need in the supplied orientation. The low crosspiece ties the rails together at their working spacing. Use the same material and settings as the full cradle.

Slide the actual panel through both grooves together. Try the eyelets and cable outlet as applicable. Stop if an edge catches, scrapes or needs force. Check the underside of the lips for sagging. Discard a sample that is warped or binds. The sliced inner wall advances at most 0.26 mm per layer across the measured sections. Check the actual print for curl or sag at the tip. A short sample checks local fit only. Test the full-length holder for bowing, end retention and corner lift.

The underside follows a circular arc from 45° at the wall to 16° from horizontal at the tip. The tip is approximately 4.97 mm thick for the P105 and 4.07 mm for the FIT0600. The overlap stays at 5.3 and 5.2 mm respectively. In the centred rigid model the 3.6 mm P105 first contacts the lip after about 1.02 mm of lift. The assumed FIT0600 eyelet envelope contacts it after about 0.63 mm. These figures depend on actual panel dimensions. They do not establish wind capacity.

## Assemble away from the bridge

1. Check the two main pins and short stop for clear slots, spring return and sound layers. Remove brims. Test plate 16 first if the fork joint is unfamiliar.
2. Fit the two uprights to the case sockets. Check that the four feet and their release catches seat fully. For a side slope, the short holder goes on the downhill end. Swap ends and turn both through 180° to reverse it. The outward pair has dedicated antenna and USB sides.
3. Feed the panel cable through the opening, keeping the P105 junction below the sheet or the FIT0600 outlet above it. With the short clip out, slide the panel towards the tree logo from the bridge end. For outward tilt this is downhill. For side tilt slide along the contour. Fit the short stop from above behind the panel. Check both tips reopen underneath. Do not force a binding panel or ferrule.
4. Approach vertically until the cradle is about 25 mm from its seat, measured perpendicular to the panel. Move the last 25 mm perpendicular to its face until the lugs nest in the upright fingers. A long diagonal approach can catch the tall antenna on a side slope. Fit the two long pins from the bridge end, with their broad flat faces parallel to the panel. Check both tips on each pin. Squeeze the tips for removal. Fit the antenna brace and move the loose cable aside for lid service.
5. Keep this assembly on the bench. Test retention, bending and wear under load before considering an outdoor installation. Secure the panel and cradle independently to the steel mount for field use, subject to the bridge owner's engineering review.

## Lid access and height

Release the eight clips and lift the lid 8 mm. Keep it level and slide it towards the bridge or towards the tree logo. Hold the cable to one side when sliding towards the logo.

- **Plates 10–12** lower the panel by 33.64 mm at 45°, 21.5 mm at 15° or 30 mm at 25°. Slide the lid out the back only. The rear path clears the modelled bracket plates. If a wall blocks the lid, take the unit off the bracket first.
- **Plates 4, 6 and 8** retain front access at 15°, 25° and 45° respectively. Choose these for servicing on a wall.
- **Plate 9** lowers both sideways 45° positions by 42 mm. The low fork turns level beyond the lugs to keep the antenna window clear. Swap the pair to reverse the tilt.

In **Slide lid**, plates 10–12 show rear travel only. For the other pairs, drag left for back, right for front. The check includes 300 mm of horizontal travel with 0.5 mm around the moving lid. Actual walls, hand access, outlet shape, cable slack and print distortion need a physical check.

| Angle | Cradle centre above case bottom, outward | Sideways |
|---:|---:|---:|
| 15° | 119 mm low or 140.5 mm tall | 125 mm |
| 25° | 135 mm low or 165 mm tall | 145 mm |
| 45° | 185 mm low or 218.64 mm tall | 155 mm |

The low 15° and 25° cradles leave at least 3.2 mm and 5.3 mm respectively above the raised lid in the model. The front clip release path has at least 2 mm of clearance measured perpendicular to the panel.

The rounded upper fingers keep the same pin and cradle dimensions. Both panel sizes share the same pairs. The smallest nominal vertical gap to the larger panel’s outlet on the tall front-exit model is 2.2 mm above the raised lid.

## Rebuild

Use the sensor Python environment from this directory. Run study.py for seated geometry, motion.py for insertion and release, `preview.py` for the Three.js viewer and `../keyed/all_plates.py --slice-check` for the combined Bambu Studio projects. The viewer uses esbuild with Three.js and the print build uses the Bambu Studio Flatpak. Run `../keyed/check_projects.py` to check the plate contents and height ranges. The model checks nominal geometry and imposed latch deflections. It does not predict spring force, panel bow, ASA warping, interlayer strength or fatigue.
