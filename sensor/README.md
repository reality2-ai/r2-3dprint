# MarikoNode · Bridge sensor enclosure

[Mechanical bill of materials](bom.md) · [R16 service ports and assembly checks](r16.md)

For the 73 mm case, P105 solar mount and RAK holders, see the
[H2S ASA print guide and fit plate](print/h2s/README.md).

The [pre-cleanup archive](https://github.com/reality2-ai/r2-3dprint/tree/sensor-pre-cleanup-20261217/sensor) preserves the older compact M8 projects, batch calculator and split solar entry.

Choose the STL folder for your radar. Both case folders include the
matching lid, Mariko tree inlay and root-fit sample.

- [Compact, 73 mm](stl/compact/r16/) for B16E2 and the intact SEN0676. Use the [shared compact lid](stl/compact/r16/compact-lid.stl).
- [Tall, 91.1 mm](stl/tall/) for the bare radar board and integral lens.
- [Shared references](stl/shared/) for the metal plates and gasket.
- [Printable bracket](stl/bracket-fit/) for the bench fit test. Print **two** [clamp plates](stl/bracket-fit/clamp-plate.stl) and **one** [full backplate](stl/bracket-fit/plate.stl) on the H2S.
- [STL checklist](stl/) for the split A1 mini backplate, A2 pod and solar mount. For steel, cut two [pressure strips](fabrication/pressure-strip.dxf).

For an existing **RAK Unify solar box**, print the [removable holder](rak-cage.md)
and keep the same steel mount. [View the RAK assembly](view/MarikoNode-73.html#RAK).

For the **73 mm case with the intact DFRobot SEN0676**, use the
[compact build notes and print files](compact.md) or open the
[top-down wiring view](view/MarikoNode-73.html#Access).
The matching compact lid and base use [eight M3 × 10 screws from below](compact.md#lid-and-seal). Its [solar slides](view/MarikoNode-73.html#Slides)
lock into the base. One [headed pin](fabrication/keeper-pin.svg) passes through both lower eyes.
Use the compact hardware list for the three panel directions.
The dimensions, base files and radar
assembly instructions below cover the taller version only.

## Bare radar board and bridge mount

[Open the offline 3D viewer](view/MarikoNode.html) or [download the 25° assembly](view/MarikoNode.glb).
**Entries** shows three fitted membranes. **Wiring** shows the route to J1.
**Rim** shows the sloped flange and the lid without the solar panel.
**Lid** switches between **Recess only** and **With insert** for the Mariko tree.
**Ports** switches between the M8 and antenna pockets on opposite ends.
**Antennas** shows the radio fittings installed.
**Lugs** looks at the two joined lugs from the bridge side. Use **Parts**
to show the keeper pin and padlock.
**Tracks** shows the upper bolt bearing on the stop and a horizontal cut through the T-slot.
**Seal** shows the lid joint closed or lifted. **Open** shows the gasket around the rim.
**Solar** compares three removable spacer pairs. Download GLB in the viewer saves the selected angle.
**Lens** looks into the recessed dome. **Socket** shows the seat and clips. **Section** shows the seated
board. **Lift** shows the box removed from its side bracket. The GLB is an
inspection model. Use the separate STLs below for printing.

![Mounted sensor, vertical bridge face and detached bracket](images/mount.png)

The 156 mm side sits parallel to the bridge. The bracket takes the weight
through two vertical tracks on that side. Nothing attaches to the bottom.
A keeper pin and an independent padlock retain the removable case on a flat plate.
The panel travels with the box and tilts independently of the radar.

## Print the socket first

![Section through the walled air gap, bare radar board in amber, main PCB in green and the lens tip level with the base on the grey bed plane](images/section.png)

![Flush lens tip inside the flared recess of the trial holder](images/lens.png)

Start with the [Ø68 trial socket project](print/radar-test.3mf)
([STL geometry](stl/tall/radar-test.stl)). This sample
repeats the lens, guides, catches and floor from the lower shell. It stays
out of the finished assembly. The factory holder and lens are absent from
both the sample and the case. The integral lens faces down through an
open, flared recess. Its tip and the flat outer floor both sit at Z = 0.
There is no second window.

**Print with the floor down and the clips up.** The first layer contacts
the bed at the centre of the dome and around the recess. Use supports
under the surrounding curve. The 0.20 mm trial slice makes a roughly
3 mm contact patch at the tip. Check for bed texture, flattening, support
scars and trapped support in the groove around the dome before testing.

1. Check a 35 × 35 × 1.2 mm dummy board first. The four corner guides give
   0.30 mm clearance per edge. The two catches overlap the edges by 0.9 mm
   and leave 0.25 mm nominal vertical play. Check that they release freely.
2. Install the bare SEN0676 from above before installing the main PCB.
   Face the radiating side down towards the lens. Route connections out
   over the wall at the two open PCB edges. Confirm the actual board revision, component
   heights, clear corner lands and clip contact areas before pressing it in.
   The PCB preview omits components. Pull the fingers apart to lift it out.
3. For ranging trials, use a solid lens without internal air cells. Match
   the resin, pigment, build orientation and process planned for the case.
   Verify the lens profile and actual antenna location. A dimensionally
   accurate print alone cannot establish microwave performance.
4. Record a baseline with an intact factory unit. Compare range offset,
   repeatability, angular response, missed targets and false returns over
   several distances. Repeat with droplets, then with the full shell,
   bracket and cables. Establish the new distance reference before use.

### Lens section and limits

The [DFRobot V1.1 drawing, pages 1 and 2](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_dimension_V1.1.pdf)
shows the 35 mm square SEN0676 PCB, 31 mm hole spacing, Ø2.6 holes and a
section through the original holder. [DFRobot's specification](https://wiki.dfrobot.com/sen0676/)
gives a 1.2 mm PCB thickness. Use the same shell material throughout the
clear aperture. No original lens, threaded body or separate insert is needed.

| Feature | Nominal CAD value | Basis |
|---|---:|---|
| Seat to flat inside face | 22.4 mm | Drawing dimension 22.4 ±0.1, interpreted as the bearing-to-face gap |
| Wall around the air gap | Ø36.6 mm inside, 1.8 mm wall | Prototype tube, sized to clear the lens and the two offset clips |
| Rise from shoulder to tip | 9.65 mm | Drawing lengths 53.65 − 8.5 − 18.5 − 17 |
| Dome diameter | 36.6 mm | Scaled section estimate |
| Tip above the print bed | 0 mm | Tip tangent to the floor plane |
| Recess mouth | Ø55.9 mm | 45° flare from the Ø36.6 shoulder to the floor |
| Edge thickness | 2.0 mm | Scaled section estimate |
| Centre thickness | 11.65 mm | Rise plus edge thickness |

The lens is one solid piece with a flat inner face. Leave the cavity above
it empty. The circular wall runs up to the board seat and keeps cables
out of the aperture. Its shape approximates the factory housing. The
centre section cuts between the corner seats, so the PCB appears to
float. The two offset catches flex outside the wall. Check both on the trial print.

[The revolved profile](src/radar.scad) follows the **outside** curve in the
section. The flat inside face is at Z = 11.65 mm. The 45° wall joins the
lens to the 2.4 mm floor. Both the lens and the board seat moved up
9.65 mm together. Check for reflections from the recess and water retained
around the dome during the ranging trials. Using the top half of the raster section
(centre at y ≈ 229.5, 330 pixels over 62 mm, shoulder x ≈ 680, tip x ≈ 731),
the fitted outward depth in mm at radius r is

```text
9.65 × [1 − (√(1 + k (r/18.3)²) − 1) / (√(1 + k) − 1)], k = 2.515
```

This fit approximates the published outline. The factory surface prescription,
material, antenna phase centre and tolerances are unknown. Verify the physical
part, especially the 2 mm web, shoulder and seat, before making a mould.
The model check compares the exported triangles with this fit and sampled
drawing points. It cannot predict the beam or ranging error. Qualify the
finished material at 77–81 GHz, including loss, moisture and print voids.
Re-establish the [measurement reference](https://wiki.dfrobot.com/sen0676/docs/20081)
and compare angular response with a factory unit.

## Wraparound lid and hollow gasket

![Lid raised on the left and closed on the right. The orange hollow tube sits in a groove between the two lips.](images/seal.png)

Print the **new base and new lid as a pair**. The four midpoint clamps
now sit inside one rounded rectangle. The wall flares out above the ports
to carry the screws, while the inside slopes in to carry the gasket.
The outer slope grows directly from the side wall. At 0.20 mm layer
height, check that the new perimeter stays attached from Z = 71.5 mm
through Z = 79.3 mm. There should be no separate strip of plastic outside
the wall at Z = 74.1 mm.
The new rim adds 12 mm in height. The four lid clamps move out by 0.5 mm.
The solar screw centres,
gasket length, PCB seats, end port height and mounting plate stay the same.

The exposed joint is on the side, 6 mm below the rim. The lid's outer
skirt overlaps the wall with 0.5 mm nominal clearance and opens downwards.
A continuous inner lip drops 3 mm into the case. Between them, the flat lid
compresses a single hollow gasket in the [rim groove](src/seal.scad).
The two lips guide the lid and shield the gasket. The tube provides the seal.

| Trial feature | Size in mm |
|---|---|
| Silicone tube | 4 OD × 2 ID, 1 wall |
| Groove | 5.4 wide × 3.2 deep, 1.1 floor |
| Centreline | 100 × 148 overall, R25 corners, 453.1 perimeter |
| Free height above rim | 0.8 |
| Closed height | 3.2, nominal 20% compression |
| Long sides | Two M3 × 10 at X = ±57, Y = 0 |
| Short ends | Two M3 × 10 at X = 0, Y = ±81.5 |
| Clamp pilots | Ø2.65 × 7.5 blind, nominal 6.7 engagement |

![Unbroken lid above the four midpoint clamps, with four vacant solar screw holes](images/lid.png)

For this test print, tap the eight Ø2.65 mm blind pilots in the plastic
for M3 screws. The four midpoint pilots are in the **underside of the lid**.
They are 7.5 mm deep and leave 1.4 mm of solid lid above them. The four
10 mm corner pilots are in the base outside the gasket. No heat-set inserts are required. Keep the bores
blind and clear of the gasket groove.

Insert four **M3 × 10 socket caps from below** through the flange with a
slim straight hex key. The 5.7 mm lid bosses sit in 6 mm deep pockets.
Two short bridges reduce the opening above each head. Check for sag and
make sure the heads sit flat. The four clamps hold the lid during service.
Four M3 × 16 corner screws through the solar feet supply
additional clamping in use. Check gasket contact with all eight installed
and again with the solar supports off. The two screw lengths appear in [Mainland Fasteners'
NZ metric range](https://www.mainlandfasteners.co.nz/2005/black/metric).
Choose a finish suitable for the site. Check actual thread depth before
tightening. The clamp screws have only 0.8 mm nominal bottom clearance.

Use an endless loop or a supplier-bonded splice on a straight section.
The length is the finished centreline, before any supplier allowance for
joining. Avoid loose butt ends. [An NZ source lists tubing in this size](https://www.rcparts.co.nz/product/water-cooling-silicone-tube-1-meter-length-od-4mm-id-2mm).
Confirm the actual material, hardness, wall tolerances, bend radius and
closing force with a gasket supplier. The [free](stl/shared/gasket.stl) and
[compressed](stl/shared/gasket-closed.stl) meshes are **reference shapes only**.
Use elastomer tubing in the prototype. The closed view approximates the
flattened tube with constant wall area. It does not model pressure or creep.

1. Print the [lid](stl/tall/lid.stl) with the logo down. Inspect the groove floor,
   both lands and the flat mating face for voids, warping and print marks.
   The sloping rim should print without support. Inspect the underside
   of the flare and the four corners for sagging.
2. Clean the groove. Lay in the tube without twist, tension or kinks. The
   lid should touch the tube before the rim. The lands on either side of
   the groove limit travel when fully seated.
3. Fit the four M3 × 10 screws from underneath before the solar supports.
   All eight holes lead to blind pilots outside the gasket. Tighten
   progressively in a cross pattern. Check for consistent contact around
   the entire perimeter, especially between fasteners. Check thread depth
   and lid deflection with the chosen material. Avoid bottoming the screws.
4. Test the empty case with dry absorbent indicators inside. Check the lid
   separately, then repeat with the intended antenna fitting and cable
   entries, panel loads and rain from several angles. Inspect after drying
   the outside. Repeat after opening, thermal cycling and reassembly.
   Any internal wetting fails the test. No IP rating has been established.

## Interchangeable solar spacers

Print **two of one angle** on their 12 mm sides as supplied. Each has its
angle recessed into the centre rib. Put the tall ends towards the bridge.
The 200 mm panel edges stay parallel to the bridge. Changing the pair
changes the slope across the 180 mm dimension and leaves the radar level.

| Pair to print | Edge height difference | Panel clearance to bridge with welded plate |
|---|---:|---:|
| [15°](stl/tall/beam-15.stl) | 46.6 mm | 24.1 mm |
| [25° default](stl/tall/beam.stl) | 76.1 mm | 29.4 mm |
| [35°](stl/tall/beam-35.stl) | 103.2 mm | 37.3 mm |

These are trial choices. Select for exposure, shading and wind at the site.
The direction of slope is fixed. All pairs share the same 93 × 141 lid
pattern and 48 × 141 panel pattern measured in the panel plane. The
180 × 200 × 6 frame is a placeholder. Confirm threaded mounting points on
the backing and tool access with the real panel. Keep fasteners clear of cells.

1. On the bench, detach the panel from underneath before undoing the four
   M3 × 16 corner screws. Leave all four perimeter screws seated.
   Recheck the complete joint afterwards.
2. Fit a matching pair with four **M3 × 16** screws through the 6 mm feet
   and 3.2 mm lid. Nominal reach into the blind pilots is 6.8 mm. Verify
   engagement in the actual plastic and recheck the lid seal after every swap.
3. Use four **M4 × 12** low-head screws from below through the Ø4.6 holes
   in the 8 mm inclined rails, assuming 4 mm usable threads in the backing.
   Check screw depth and short hex key access before tightening. Both sizes
   appear in [Mainland Fasteners' NZ range](https://www.mainlandfasteners.co.nz/2039/metric/low-head).

## Push-through cable entries

![Three membrane positions on the outward wall, with a trial solar harness to J1 on the right](images/entries.png)

Use **one [WISKA QUIXX EMT 16 LG, part 10062559](https://www.wiska.com/en/30/pde/10062559/emt-16-lg.html)
per open hole**. The TPE membrane is separate hardware.
[Mardag NZ](https://www.mardag.co.nz/product/membrane-push-in-gland-m16-2/) lists the membrane individually as EMT16. WISKA specifies
a 2 mm wall, Ø16–17.2 mm drilling, Ø21 mm outside diameter and a 1–9 mm
cable. The CAD uses a Ø16.6 mm hole. The manufacturer's IP66 rating
applies to the component. Test the printed enclosure separately.

| +X wall at Z = 59 mm | Y (mm) | Standard print | Three-hole print |
|---|---:|---|---|
| Solar, nearest antennas | +26.25 | Open | Open |
| Extra sensor 1 | −17 | Solid | Open |
| Extra sensor 2 | −47 | Solid | Open |

Choose the standard [dual-radio](stl/tall/base.stl) or [LoRa](stl/tall/base-lora.stl)
base to leave two spare positions solid. The small conical marks are only
0.35 mm deep. With electronics removed, drill at the marks if required,
support the thin wall and deburr both sides. For three factory-open holes,
print [dual-radio](stl/tall/base-three.stl) or [LoRa](stl/tall/base-lora-three.stl)
and fit all three membranes. Leave unused membranes intact. This adds
cable routes only. Check the board interfaces and available power before
connecting any additional sensors.

1. Try the plain round hole on the [test strip](stl/tall/port-test.stl).
   Check the printed bore and both flat faces. Fit a membrane and test
   with the actual cable before printing a whole case.
2. Use one round jacketed cable per entry. Feed the unterminated solar
   cable through the flexible membrane, leave a drip loop outside and
   secure the cable separately for strain relief. Replace a pierced
   membrane when removing a cable. Test for leaks before fitting electronics.
3. Terminate the internal lead in a two-pin JST ZH housing (ZHR-2) for J1.
   The submitted B14 and B16 engineering board place J1 at X = −30.5,
   Y = +26.25 in case coordinates. J1 pin 1 is GND and pin 2 is solar
   positive. Verify the board revision, harness polarity and panel
   compatibility before connection. The viewer shows a trial Ø4 mm
   cable path. Check actual components, bends and slack on the populated PCB.
4. The panel feet can go on after the lid is sealed. To add power later
   without reopening the case, pre-wire a short lead with a suitable
   sealed external disconnect and cap. Otherwise open the lid to reach J1.

## M8 service connector and antenna pockets

![M8 recess on the left, LoRa and Wi-Fi recesses on the right](images/ports.png)

Gold highlights the plastic seating faces. The five-pin M8 service
connector sits at the −Y end, opposite the antennas. All three end ports
share a centre height of 61.5 mm above the flat base.

**Seat the main PCB before fitting the bulkheads.** The M8 barrel now
extends over the board edge and blocks straight insertion and removal.
Install the M8 before the battery holder for access to the inside nut.
Route the tails to J12 and J15 on B14 or B16. Check the actual wiring
and bend clearance before closing the lid.

All base variants include the M8 opening. The [dual-radio shell](stl/tall/base.stl) has both
antenna pockets. The [LoRa-only shell](stl/tall/base-lora.stl) omits Wi-Fi,
and the legacy rail shell has no antenna openings.

| Fitting | Centre X, Z (mm) | Trial bore | Hardware across corners | Pocket across flats |
|---|---|---|---|---|
| M8 | −20, 61.5 | Ø8.4 mm | 11 mm | 9.93 mm |
| LoRa RP-SMA | +20, 61.5 | Ø6.5 mm | 13 mm | 11.66 mm |
| Wi-Fi RP-SMA | −20, 61.5 | Ø6.5 mm | 13 mm | 11.66 mm |

The outside hex pockets capture the fittings against rotation. Each pocket
adds 0.20 mm clearance per flat to the measured hex. Each Ø16 mm collar
projects 1.6 mm and leaves 4 mm between the flat clamping faces. The collars
have sloped lower edges. Check the cable and nut clearances under the
flare. The model reserves a Ø24 mm path for the M8 plug from Y = −81 mm
outwards.

**Print the [connector test piece](stl/tall/port-test.stl) first.** Stand it on
its foot as supplied to reproduce the horizontal holes. Use the smaller
hex for M8, the larger hex for either antenna, and the plain Ø16.6 hole
for the cable membrane.
Confirm the barrel diameter, hex engagement, nut and seal compression,
thread reach and cap clearance. Use the hardware's panel seal and leak
test each joint. The hex pocket only prevents rotation. Adjust the
[port dimensions](src/ports.scad) and matching fit checks if needed.

### Wi-Fi and LoRa antennas

| Radio | X in mm | Trial upright | Board connection |
|---|---:|---:|---|
| Wi-Fi | −20 | 110 mm | External antenna version of U8 required |
| LoRa | +20 | 150 mm | RP-SMA pigtail to U10 IPEX per B16 EXT08 and EXT09 |

**Existing B16 boards** specify ESP32-S3-WROOM-1-N8R8 at U8 in
`MarikoNode-BOM.csv`. It has a PCB antenna. The
[Espressif module datasheet](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)
identifies the ESP32-S3-WROOM-1U as the external-connector variant. Verify
the module, footprint, cable routing and radio requirements with the PCB
designer. For the current onboard Wi-Fi version use the
[LoRa-only base](stl/tall/base-lora.stl) to leave the Wi-Fi position solid.

The elbows reach 40 mm beyond the wall. Both trial uprights have Ø14
maximum diameter and 11 mm nominal side clearance past the panel.
Measure the actual connectors, keying, gaskets, thread lengths and elbows.
Internal cables and component heights are omitted. Check strain relief,
antenna separation and installed radio performance with the panel, battery
and bridge present. Fit sealed bulkheads and leak test every opening.
See [antenna.scad](src/antenna.scad).

## Recessed lid logo

The lid uses the [Heltec router lid's tree profile and depth](../router-heltec/src/router_heltec_case.scad).
The tree alone is 80 mm wide, centred between the solar feet and recessed
0.8 mm into the 3.2 mm lid. The remaining wall is 2.4 mm thick.

Print the [lid](stl/tall/lid.stl) with the tree against the bed and both lips
growing upwards. Check the branch tips and bridging in preview. The
installed panel covers the tree from directly above.

For a contrasting colour, use the **same two print files as the Heltec
router** at 100% scale. The lid prints separately, without an insert.

1. Try the [root fit piece](stl/tall/logo-root-fit.stl)
   first. It tests three root grips in the actual recess.
2. Print the [full router insert](stl/tall/logo-inlay.stl)
   flat as supplied in a contrasting filament. Use 0.2 mm layers including
   the first layer. The first layer enters the recess first. The 1.2 mm tree
   sits 0.8 mm into the lid and stands 0.4 mm above it.
3. Check the six grip points without forcing the fine branches. The
   nominal model has 0.05 mm clearance per side except at the six local
   grips. Verify physical fit and outdoor retention before use.
   See the [router instructions](../router-heltec/README.md) for fit tuning.

The assembly preview imports the router insert directly. Set `show_inlay`
to false in OpenSCAD for the bare recess. Both views use the same lid STL.

## Bridge interface

The bridge face is X = −111 mm on the welded version. +Z is up and +Y
runs along the bridge. Check for a plumb face and level mounting line.
The bracket has no levelling adjustment.

### Flat plate with four welded bolts

Use the [1:1 DXF](fabrication/welded-plate.dxf) with the
[plate blank](stl/shared/welded-plate.stl) and [closed-end base](stl/tall/base.stl).
The DXF contains only the outline and bridge holes. The four bolt ends sit
on solid plate. The coordinates below are in mm from the bottom left,
viewed from the case.

| Feature | Dimensions | Horizontal centres | Heights |
|---|---|---|---|
| Flat blank | 208 × 72 × 8 | | |
| Top and bottom rows | Ø8.6 clearance for nominal M8 | 14, 44, 104, 164, 194 | 11, 61 |
| A2 pod | Ø2.5 drill, tap M3 × 0.5 through | 88, 119 | 16, 67 |
| End midpoints | Ø8.6 clearance for nominal M8 | 14, 194 | 36 |
| Four bolt ends | M10 × 40 with heads outwards | 67, 141 | 26, 55 |

The [12 anchor positions](view/MarikoNode.html#Bracket) keep the original
180 × 50 mm corner pattern and add a centred 120 × 50 mm rectangle.
The centre column gives a 50 mm vertical pair. Each end column has a
25 mm vertical pitch. Both flat plates use this layout.

Fit the plate before lowering the case. The CAD checks allow a Ø22 mm
socket past the studs with the case off and a Ø18 × 8 mm head and washer
envelope with the case installed. Check the actual anchors, projection and
weld beads. The positions are alternatives. Select the anchor pattern and
verify the perforated plate for the site loads and substrate.

The model assumes **16 mm across flats**, 6.4 mm head thickness and
40 mm from plate face to underside of head. Set one flat uppermost on each
head. Both upper flats must sit level, 63 mm above the bottom of the plate.
Measure after fabrication and finishing. Check free travel, wobble and
both bearing surfaces with a trial print. CAD omits threads and weld beads.

![Left, upper bolt flat bearing on the closed track. Right, horizontal section showing the head behind the retaining lips.](images/tracks.png)

The two upper bolt heads support the vertical load. Each stop spans the
full 34 mm track width and has 10 mm of material above the bearing plane
at Z = 57 mm. The two 7 mm side walls slope inwards over the final 3 mm,
leaving a 14 mm flat above the bolt. The lower bolts guide the case and
help restrain rotation. Uneven mounting can put most of the load on one stop.

The straight T-slot has a 20 mm wide, 8.3 mm deep head channel with
0.8 mm corner radii. The 13 mm throat admits the shank. A 16 mm hex
measures 18.48 mm across opposite corners, leaving 0.76 mm nominal
clearance on each side. The test sweeps the head over 90 mm of travel
with ±0.5 mm offsets along and across the bolt axis. Check the actual
finished heads and spacing, including any coating.

Both 8 mm locking lugs join the outer sides of the tracks over the bottom
20 mm. The track centres are 37 mm either side of the case centreline.
The padlock lug is at Y = −58 mm and the keeper lug at Y = +58 mm.
Their Ø7 mm holes share an axis at X = −82 mm, Z = 10 mm. The same
base fits the welded and tapped plates. The earlier rail base keeps
its single offset lock eye.

**Print [one track](stl/tall/track-test.stl) before the whole base.** Try each
bolt pair in turn. Check the bridged ceiling for sag and make sure the
upper flat seats fully, the head slides freely and the lips retain it.
This sample checks fit only. On the full case, verify both flats bear
together and check the keeper and lock. The larger stops leave the nominal
bolt contact area unchanged. Check for long-term deflection and cracking
under representative loads and temperatures before deployment.
[Printed PETG can creep under sustained load](https://pmc.ncbi.nlm.nih.gov/articles/PMC12349189/).
No working load has been established.

[The Bolt Holder NZ](https://theboltholder.co.nz/view-product/bolts-metric/m10x40-hex-boltnut-full-thrd-4p6-galv)
lists this size with a 16 mm head. [Milsons](https://milsons.co.nz/hex-bolt-nut-and-set-screw-across-the-flats-sizes/)
also lists 17 mm DIN heads, which can bind. The supplier listing confirms
size only. Have a fabricator specify weldable stock, weld procedure and
corrosion protection. [Welding can change heat-treated bolt strength](https://www.portlandbolt.com/technical/faqs/welding-high-strength-anchor-bolts/).
[WorkSafe NZ covers welding fume controls](https://www.worksafe.govt.nz/topic-and-industry/welding/health-safety-in-welding/).
Have loads, anchors, attachment and retention reviewed for the specific bridge.

1. Lower the tracks over the bolt heads until the two closed ends rest on
   the upper flats. Keep the radar dome clear.
2. The +Y ear accepts a trial Ø6 × 50 keeper pin beneath the lower bolt.
   Check access and axial retention with a captive quick-release pin.
3. Run the padlock's lower leg through the −Y ear's Ø7 hole and wrap the
   shackle around the other lower bolt. The nominal Ø6 shackle has 20 mm
   leg centres and 44 mm straight reach. Check that the actual lock can open,
   thread through and close.
4. Remove the lock, withdraw the pin towards +Y and lift the case. Allow
   90 mm travel plus hand and cable clearance. See [slide.scad](test/slide.scad).

### Alternative tapped plate

The [tapped plate DXF](fabrication/bridge-plate.dxf) and [blank](stl/shared/plate.stl)
retain four Ø5 pilots for M6 × 1 at 74 × 28 centres. This version uses
the same closed-end base with the bridge at X = −108. Each M6 × 45 button
head (Ø10.5 × 3.3) holds a Ø10 × 28 tube, Ø18 × 2 washer, Ø10 × 8 tube
and second Ø18 × 2 washer in that order from the plate. The upper outer
washers carry the case. Verify the nominal 5 mm engagement and retention.

### Earlier rail alternatives

Use the [open-ended rail base](stl/tall/rail-base.stl) only with the
[printed snap bracket](stl/tall/bracket.stl) or the earlier
[fabricated T-rail bracket](stl/tall/metal-bracket.stl). These carry the case
on lower stops. The printed version has a spring catch, and the T-rail uses
a Ø5 transverse pin. Both retain the original stacked lock eyes. The open
tracks lack the upper stops needed for the flat plate.

## Full prototype

![Exploded internals, base and radar test piece](images/fit.png)

| Part | Quantity | Details |
|---|---:|---|
| [Lower shell](stl/tall/base.stl) | 1 | Print floor down. Support the curved underside. Use fully solid material throughout the lens. Check support under the two catch noses and lock bore. |
| [Welded plate](fabrication/welded-plate.dxf) | 1 | Flat stock with four M10 × 40 bolts. Check both upper flats. |
| [Lid](stl/tall/lid.stl) | 1 | Logo down. Four M3 × 10 clamps plus four M3 × 16 solar screws. |
| [Tube gasket](#wraparound-lid-and-hollow-gasket) | 1 | Endless silicone loop. Reference meshes show both states. |
| [Optional tree insert](stl/tall/logo-inlay.stl) | 1 | Reuse the Heltec router print in a contrasting colour. |
| [Solar spacers](#interchangeable-solar-spacers) | 2 | Choose a matching pair. Tall ends towards the bridge (−X). |

Trial dimensions are in millimetres. The 108 × 156 nominal body widens to
122 × 171 at the rim. The lid spans 127 × 176. The closed case measures
154.5 × 176 × 91.1 including the lock ear, before screws and fittings. The welded assembly is 54.4 × 208 × 72 before bridge fixings.
### B14 and B16 mounting check

The submitted B14 (`r2-pcbs` commit `d5084df`) and the 13 December 2026
B16 engineering layout share the same 87 × 137 × 1.6 mm outline and four
Ø3.2 mm non-plated holes. KiCad drill coordinates are measured right and
down from the top left of the board bounds. The antenna end faces +Y.

| Holes, left to right | KiCad X | KiCad Y | Shell X | Shell Y |
|---|---|---|---|---|
| H3, H4 | 6, 81 | 20 | −37.5, +37.5 | +48.5 |
| H1, H2 | 6, 81 | 117 | −37.5, +37.5 | −48.5 |

All base STLs have Ø7 mm seats at Z = 46.7 on this 75 × 97 mm
pattern. The Ø2.65 mm blind pilots are for tapping M3. Dry-fit the PCB
and start all four screws loosely before tightening. A nominal Ø3 mm
shank has only 0.10 mm radial clearance. The radar board sits at Z = 34.05
on four corner supports. Its two edge clips leave the screw holes unused.
The bare radar PCB top is at Z = 35.25 mm, leaving 11.45 mm to the main
PCB underside. Allow for solder tails, components and the wire bend when
checking the populated boards.

**For B14 tests, leave the pictured battery holder off the board.** Its
position overlaps the B14 radar connector J6 and other components. The
two- or three-cell [holder](../battery-holder/) shown at (0, −17.2) uses
the B16 layout. Its 61.5 × 72 mm pack envelope including 0.8 mm tape
leaves 17.1 mm overhead.

**Bench prototype only.** The integrated floor removes the radar joint.
The lid seal and bulkheads still need physical testing. Check the membrane grip, cable strain relief and drip loop with the actual panel.
The inward rim creates an undercut for a straight-pull core. Review split
or collapsible tooling with the mould maker before committing. Also
review the 11.65 mm central thickness for shrinkage and voids, the draft,
the snap undercuts, dovetail cores, lock bore tooling and gate location.
Qualify the resulting surface, seal, latch fatigue, solar wind loading, side
attachment and independent retention before any outdoor deployment.

## Bambu Lab A1 mini

**Open the matching file as a project in Bambu Studio.**

| Cable seats | Wi-Fi + LoRa | LoRa only |
|---|---|---|
| Solar open, two spare pads solid | [Standard](print/base.3mf) | [Standard](print/base-lora.3mf) |
| Three open | [Three membranes](print/base-three.3mf) | [Three membranes](print/base-lora-three.3mf) |

These unsliced projects include the base, its support painting and the
solid shell settings. An STL alone carries only the geometry. Print the [matching lid](stl/tall/lid.stl)
separately with the logo down.

### Keep the radar lens solid

![Bambu Studio paths at Z = 6 mm. Five top layers leave a grid through the lens. Sixty give solid infill.](images/lens-infill.png)

1. Open the [radar test project](print/radar-test.3mf) or the matching
   base project. Keep **0.20 mm layers**, **60 top shell layers** and
   **100% top surface density**. The 12 mm solid depth covers the thickest
   part of the 11.65 mm lens. Leave sparse infill at 15% elsewhere.
2. Slice and select **Line Type** in Preview. Scrub through the centre of
   the dome from the bed to Z = 11.6 mm. Look for closely spaced solid
   paths. Toggle **Sparse infill** to check that no grid crosses the dome.
   The comparison above shows the same trial socket at Z = 6 mm with
   only the top shell layer count changed.
3. Check that the flat face above the dome stays clear of clip supports.
   The air gap above it stays empty up to the PCB seat at Z = 34.05 mm.
   Check again after changing the profile, layer height or orientation.
   Solid toolpaths cannot rule out physical voids or verify radar performance.

Use **Normal (manual)** supports with **Snug** style. The projects enforce
support under the curved lens and two radar catch noses and block it on
the flat lens face, under the sloping rim and under the four short screw-seat
bridges. If towers appear under the rim,
reopen the 3MF as a project and check the support type before slicing.
When painting an STL by hand, leave the sloping rim,
connector collars and tracks clear. The stop ceilings bridge across the
13–14 mm slots. Try the [track](stl/tall/track-test.stl) with supports off
and check for sag against the actual bolt heads. If the flat does not
seat fully, add local support at both stops before printing the case.

| Dual-radio base | Support PETG | Total PETG | Estimated time |
|---|---:|---:|---:|
| Previous rim with gap, solar open, automatic supports | 41.7 g | 388 g | 15 h 06 min |
| Continuous rim and radar wall, solar open, automatic supports | 19.3 g | 373 g | 14 h 32 min |
| Continuous rim and radar wall, solar open, painted supports | 0.8 g | 354 g | 13 h 27 min |
| Continuous rim and radar wall, three open, painted supports | 0.8 g | 353 g | 13 h 25 min |

The continuous slope eliminates the support towers along the sides.
Automatic supports on the STL can still reach the four flat screw seats.
The 3MF projects block support under these short bridges.
Support mass estimates use positive extrusion on support, interface and
transition paths in the sliced G-code, with Ø1.75 mm PETG at 1.27 g/cm³.
The LoRa-only base sliced at 354 g in 13 h 23 min with the spares solid
and 353 g in 13 h 24 min with all three open. The lid sliced at 65 g in
2 h 21 min with supports off. The connector test strip used 13 g in
51 minutes. The standalone radar socket sliced at 29 g in 1 h 34 min,
including 0.8 g of support. These are estimates before test prints.

The [A1 mini build volume](https://cdn1.bambulab.com/documentation/quick-start-f507128172bdf/Quick%20start%20guide%20-%20A1%20mini-EN.pdf#page=14)
is 180 × 180 × 180 mm. The following parts sliced individually at 100%
scale in Bambu Studio 2.9.2 using the A1 mini 0.4 mm profile. Centre the
bounding box of each part on the plate. Keep the long edge parallel to
a bed edge. Auto-arrange failed to place the lid in the CLI trial.

| Part | Bounding box in mm | Trial orientation and adhesion |
|---|---|---|
| Lid | 127 × 176 × 9.2 | Logo face down and lips up. No supports, skirt or brim. Only 2 mm spare at either end. |
| Router insert | 80.08 × 88.4 × 1.2 | Flat as supplied, separate from the lid. |
| Base | 152 × 171 × 87.9 | Floor down as supplied, open rim up. Painted supports and 3 mm outer brim. |
| Track test piece | 17 × 34 × 67 | Open end down. Supports off, four walls and 3 mm outer brim. Check that the stop slices solid. |
| Connector test piece | 82 × 12 × 28 | Upright on its foot. Normal supports and 3 mm outer brim. |
| Radar test piece | 68 × 68 × 39 | Flat ring down, clips up. Painted supports and 3 mm outer brim. |
| 15°, 25° or 35° spacer | 108 × 70.76, 96.22 or 122.43 × 12 | Supplied orientation. Print twice at the chosen angle. |

The fit trial used Generic PETG, textured PEI, 0.20 mm layers, four walls,
no skirt and narrow internal solid infill detection disabled. The bases
and the radar and track test pieces used 60 top shell layers to keep the
lens and track stops solid. Where supported, use rectilinear interfaces. These are slicing checks only. Inspect the
layer preview for a fully solid lens, removable supports under the dome
and catches, and a clear gasket groove. Test the
small radar piece before committing to the shell. The 208 mm welded plate
is metal stock. The silicone loop, membranes and solar panel are separate hardware.

## Rebuild

Use OpenSCAD on PATH or set `OPENSCAD` to its executable. Run from the
repository root. [fit.scad](test/fit.scad) previews the stack with `lift=0`
for the assembled position.

```sh
python3 -m pip install numpy scipy trimesh manifold3d
python3 sensor/scripts/build.py
python3 sensor/scripts/build.py --check-only
python3 sensor/scripts/plate_dxf.py
python3 -m pip install vtk
python3 sensor/scripts/render.py
npm ci --prefix sensor/scripts/preview
sh sensor/scripts/preview/pack.sh
```

The independent nominal checks cover solid integrity, lens profile, continuous cavity wall, floor,
slot insertion with snap noses excluded, catch engagement, the main board,
battery envelope, adjacent 0.20 mm rim layers, both continuous lips, groove floor, gasket contact bands,
blind screw positions, underside tool clearance, membrane seats and J1 harness, hex pockets, M8 access, side attachment, swept bolt-head clearance, both track-to-lug joints, lock and panel.
They do not model flexure, loads or RF performance. Review the check targets
when changing dimensions. Rebuild the offline viewer and GLB after every geometry change.
The print projects are separate snapshots. If a base changes, replace its mesh
and repaint the two noses and the underside of the lens (downward faces
within 35° of horizontal inside the Ø36.6 aperture). Paint support blockers
on the flat inner face of the lens, the underside of the rim and the four
clamp seats. Update the test project with the same lens and clip settings.
Re-slice and inspect solid fill and support paths before replacing the projects.
