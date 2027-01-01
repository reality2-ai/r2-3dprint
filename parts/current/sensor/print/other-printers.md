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

**180 mm beds** · Both cradles and the tall 45° sideways upright need a larger printer. Print other uprights individually. For 45° outward, rotate the antenna part +33° and USB part −34° about Z after placing the foot and fork modifiers. Use a 5 mm outer brim. Leave the 177 mm shell unbrimmed and check excluded areas.

The antenna brace holds both 14 mm shafts 37 mm from the end wall. Check the hinge positions and the 11.6 mm openings before putting load on either socket. The three dots face down when installed.

Folder 04 includes the reinforced antenna brace and the tapered-slot solar pins. Check that the slot stays open, from 2.2 mm inside the lug to 2.8 mm at the tips. The new solid dovetail feet require the matching new case. The rounded ends on the A3 release slots are permanent.

## Settings to enter in your slicer

**Taller entrance lips, 26 December 2026** — Both cradle meshes now have
3.5 mm entrance stops, tapering to 3 mm towards the rails: 1 mm higher than
the previous version. Reprint only the matching cradle in folder 11 or 12.
The FIT0600 includes local eyelet clearance for the increased insertion bow.
Keep the existing uprights and pins. The nominal bowed insertion path passes
CAD checks; physical fit and retention of these taller lips remain untested.

Both formats carry geometry only. These are starting points from the Bambu projects. Check your printer and filament profile for temperatures and cooling. Preview the first layer, narrow bridges and moving joints before printing.

**Brim adhesion trial, 28 December 2026** · All enabled brims in the H2S ASA,
A1 PETG and A1 mini PETG projects now use a **0.05 mm brim-object gap**.
For H2S upright and cradle folders **05–12**, use an **8 mm outer brim**.
Retain the existing widths elsewhere and leave previously unbrimmed parts
unbrimmed, including cases on 180 mm beds. This follows reported H2S ASA
bed lifting and weak brim attachment. Keep the solid reinforcement. Trim
the closer brim after cooling and check flatness and removal on the next
physical print. Brims remain one layer; slicing does not establish adhesion.

- **General** — 0.4 mm nozzle, 0.20 mm layers, textured PEI, automatic supports off. H2S ASA uses two walls, five top and three bottom layers, 15% grid. A1 PETG uses four walls, five top and bottom layers, 25% gyroid. Start with 5 mm outer brims and 0.05 mm separation where space allows; use 8 mm for H2S uprights and all cradles.
- **Shell** — Base down. Use eight top layers (1.6 mm) and 30 mm/s bridges. Keep 90 top layers only in two 18 × 36 × 70 mm track modifiers centred at (X,Y,Z) = (−45.5,±37.5,35), relative to the centre of the shell's XY bounding box and the print bed. At each socket use a 24 × 16 mm modifier footprint at (X,Y) = (−29,+81.5), (+61.3,+81.5), (+59,−81.5) and (−31.3,−81.5) in that same datum. The bridge tracks shift this datum 15 mm from the case centre. From Z5 to Z51 match the shell's wall count and use 350 top layers (local solid fill). From Z51 to Z70 use two walls and 100 top layers, with bridge angle 90° to span the 3.1 mm head pocket along Y. Check solid fill and bridge direction in preview. Each socket mesh includes a 0.55 mm break-away membrane: snip its middle, remove both halves and pare the edges flush before fitting the uprights. Leave automatic supports off.
- **Lid** — Outline down. Use 30 mm/s bridges. The reference bridge angle is 17° in Bambu Studio. Check that lines cross the grooves in your slicer.
- **Reinforced clips and pins** — Five walls, solid through the part (60 top layers at 0.20 mm), 10 mm outer brim, 0.05 mm separation. Leave at least 22 mm between parts. Trim around arms, pin slots and tips.
- **Uprights and cradle** — Two walls. Check that bridges cross the short dimension of each arched pocket. The projects reinforce both upright feet with solid fill. Use two 22 × 50 × 20 mm solid modifier boxes per upright (100 top layers at 0.20 mm). For the antenna or short piece, measure centres from the lower-left of its XY bounds at (7, 24) and (97.3, 24) mm. For USB or tall, measure left and down from the upper-right. Centre both at Z9.5. Rotate the modifiers with the part. Check the sliced preview has no sparse infill in either dovetail, post root or case socket. Modifiers are slicer settings, never separate printed parts.
- **Upper pin joints** — Fill the following regions solid with two perimeter walls. The Bambu projects use 350 top layers locally. In other slicers use a local solid fill setting. Keep the normal infill elsewhere. Inspect the sliced pin holes and arched pockets for short transverse bridges.
  - **Outward upright** — Centre an 80 × 25 mm rectangle on the middle pin hole in plan, long axis parallel to the pin, through the full print height. Rotate it with the part on a diagonal bed layout.
  - **Sideways upright** — Use 80 mm along the pin, centred across the three fingers. Start at the outer end of the fingers and extend towards the feet through the full print height. For short and tall respectively use 30.67 and 24.95 mm at 15°, 40.60 and 26.80 mm at 25°, or 28.40 mm for both at 45°.
  - **Both cradles** — Apply two 61.5 × 28 mm solid regions from the bed to 24.5 mm. Centre them 104 mm from the entrance end along the rails and 68 mm either side of the centreline. Each covers both lugs on one rail and the pocket between them.
- **Cradle** — Lugs down, 8 mm outer brim. Use 0.16 mm layers from Z12.6 to 23 mm for the flared supports on both models. Set 0.08 mm layers on the curved retaining lips from Z27 to 32.6 mm for P105 or Z28.6 to 34.2 mm for FIT0600. Keep the rest at 0.20 mm. The P105 with brim needs about 254.5 mm of clear bed width.
- **Front tree** — Variable line width (Arachne), five walls, six top and bottom layers, no brim.

## Separate builds

**Upright fit test** is one actual relieved dovetail with a short grip. Keep
its supplied face down; use two walls, solid fill, 0.20 mm layers and an
8 mm brim with a 0.05 mm gap. The full uprights use selected comparison foot 2: 0.15 mm relief
per upper/lower face plus 0.05 mm back-face relief (0.25 mm nominal back
gap), and fit existing dovetail sockets. Cool and trim the
print; clear the socket web and remnants. Test all four sockets by hand
before printing a full pair. Do not hammer, and replace any split case.

**Socket roof test** is a short section of the actual socket, including its
break-away mouth membrane. For the H2S ASA trial use two walls, solid fill,
0.20 mm layers, 30 mm/s bridges along Y and a 5 mm brim. Keep its supplied
orientation. Check roof finish, web removal and upright fit before a full case.

**RAK and track test** contains the alternative RAK cage and a single track gauge. Use the gauge to check the M10 head seats flat under the retaining lip. Both use the Revision E stud spacing of 75 × 30 mm.

**Bench bracket** simulates the steel hardware. Print 01 to test threads first. For a full kit print 02 and either 03 (one-piece plate) or 04 (split). Keep the studs and nuts upright. Try 0.20 mm first layer, 0.15 mm subsequent layers, four walls, six top and bottom layers and 20% gyroid in PETG. Each stud takes one lock nut and one clamp nut. Use both clamp plates. Trial parts are separate from the full kit.

Check physical fit and retention on a supported, empty case. Keep the printed bracket off the bridge. This print set has no verified wind, strength or weather rating.
