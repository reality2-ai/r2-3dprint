# MarikoNode parts for other printers

Extract either MarikoNode-STLs.zip or MarikoNode-3MFs.zip. Import the individual files in **millimetres, at 100% scale**, as separate objects. Keep the supplied print faces. Centre or arrange the objects on your own bed. A folder is a group of parts, so split it over as many print runs as necessary. The prefix is the **total quantity**. For example, load `8x lid clip.stl` once and make seven copies.

## Choose five folders

These numbers and names follow the H2S plates. For **B16, P105, 25° outward**, use **02, 03, 04, 07, 11**. For B14 change 02 to 01.

| Choose | Folders |
|---|---|
| One shell and its battery holder | 01 B14, two cells with USB pocket · 02 B16, three cells. Each includes two seal joiners, one spare. |
| Lid and clips | 03 outline lid and 04 reinforced clips and pins. The cable guide is optional. |
| One upright pair | Outward with rear lid exit 05 / 07 / 09 for 15° / 25° / 45°. Side tilt 06 / 08 / 10 for the same angles. Swap short and tall to reverse the slope. |
| One cradle | 11 Voltaic P105 or 12 DFRobot FIT0600. Allow 238.5 × 162 or 296 × 162 mm respectively, plus the brim on all sides. Both stops are integral to the cradle. Use the two long pins from 04 for the uprights. |

**13** is the optional B16 A3 slide-in vibration pod for **bench fit only**. Snip the web at each catch. The B16 port is **SENSOR ONLY / NO ETHERNET / NO PoE**. **14** is the optional contrasting tree. Dry-fit and glue it into the front recess.

**180 mm beds** · Both cradles and the tall 45° sideways upright need a larger printer. Print other uprights individually. For 45° outward, rotate the antenna part +33° and USB part −34° about Z after placing the foot modifiers. Use a 5 mm outer brim. Leave the 177 mm shell unbrimmed and check excluded areas.

The antenna brace holds both 14 mm shafts 37 mm from the end wall. Check the hinge positions and the 11.6 mm openings before putting load on either socket. The three dots face down when installed.

## Settings to enter in your slicer

Both formats carry geometry only. These are starting points from the Bambu projects. Check your printer and filament profile for temperatures and cooling. Preview the first layer, narrow bridges and moving joints before printing.

- **General** — 0.4 mm nozzle, 0.20 mm layers, textured PEI, automatic supports off. H2S ASA uses two walls, five top and three bottom layers, 15% grid. A1 PETG uses four walls, five top and bottom layers, 25% gyroid. Start with 5 mm outer brims and 0.15 mm separation where space allows.
- **Shell** — Base down. Use 90 top layers to fill the track roofs and 30 mm/s bridges across the narrow span. Remove the four built-in breakaway webs at the solar sockets before assembly.
- **Lid** — Outline down. Use 30 mm/s bridges. The reference bridge angle is 17° in Bambu Studio. Check that lines cross the grooves in your slicer.
- **Reinforced clips and pins** — Five walls, solid through the part (60 top layers at 0.20 mm), 10 mm outer brim, 0.05 mm separation. Leave at least 22 mm between parts. Trim around arms, pin slots and tips.
- **Uprights and cradle** — Two walls. Check that bridges cross the short dimension of each arched pocket. The projects reinforce both upright feet with solid fill. Use two 9.6 × 32 × 16 mm solid modifier boxes per upright. For the antenna or short piece, measure centres from the lower-left of its XY bounds at (4.2, 32.76) and (80.2, 32.76) mm. For USB or tall, measure left and down from the upper-right. Centre both at Z7.5. Check the preview covers the two spring roots. Modifiers are slicer settings, never separate printed parts.
- **Cradle** — Lugs down, 8 mm outer brim. Use 0.16 mm layers from Z12.6 to 23 mm for the flared supports on both models. Set 0.08 mm layers on the curved retaining lips from Z27 to 32.6 mm for P105 or Z28.6 to 34.2 mm for FIT0600. Keep the rest at 0.20 mm. The P105 with brim needs about 254.5 mm of clear bed width.
- **Front tree** — Variable line width (Arachne), five walls, six top and bottom layers, no brim.

## Separate builds

**RAK and track test** contains the alternative RAK cage and a single track gauge. Use the gauge to check the M10 head seats flat under the retaining lip. Both use the Revision E stud spacing of 75 × 30 mm.

**Bench bracket** simulates the steel hardware. Print 01 to test threads first. For a full kit print 02 and either 03 (one-piece plate) or 04 (split). Keep the studs and nuts upright. Try 0.20 mm first layer, 0.15 mm subsequent layers, four walls, six top and bottom layers and 20% gyroid in PETG. Each stud takes one lock nut and one clamp nut. Use both clamp plates. Trial parts are separate from the full kit.

Check physical fit and retention on a supported, empty case. Keep the printed bracket off the bridge. This print set has no verified wind, strength or weather rating.
