# MarikoNode · 73 mm case for the intact DFRobot SEN0676

**Bambu Lab H2S** — [ASA print guide](print/h2s/README.md) · [Eight fit samples](print/h2s/fit-plate.3mf) · [Four-entry base](print/h2s/compact-four.3mf)

The viewer and H2S projects use [reinforced solar spacers, carrier and joint samples](stl/compact/h2s/).
The original A1 mini PETG projects and STLs are linked below.

[Open the 3D viewer](view/MarikoNode-73.html) · [Structural tests](strength.md) · [Inspect the wiring](view/MarikoNode-73.html#Access) · [See the radar seat](view/MarikoNode-73.html#Socket) · [Download the assembly](view/MarikoNode-73.glb)

The closed case is 73 mm high, 18.1 mm shorter than the [bare-board version](README.md).
The factory lens projects 21.65 mm below the floor, giving **94.65 mm from lid to lens tip**
before adding the solar panel. The base prints flat with the radar removed.

![Complete case with 25° panel and both antennas](images/compact-assembled.png)

[Exploded assembly](view/MarikoNode-73.html#Exploded) · [Solar mount only](view/MarikoNode-73.html#SolarExploded) · [Remove the complete carrier](view/MarikoNode-73.html#Remove)

![Enclosure parts and solar assembly in two separate stacks](images/compact-exploded.png)

## Enclosure and bridge mount

The same bracket accepts the [RAK holder](rak-cage.md).
[Switch to the RAK box](view/MarikoNode-73.html#RAK).

The lid has a bevel around the flat logo face and a smaller bevel on the skirt.
All eight screws enter from underneath, outside the tube gasket. The shell has a chamfer
at the bed and flared feet on the four PCB posts. The rails have rounded edges
and curved transitions into the wall. The 10 mm roofs over the bolt heads are unchanged. Both lower eyes now
have 14 mm wide, 24 mm high roots. Their Ø7 bores run at Z = 7 mm,
0.5 mm higher than before.

### Printable bracket for bench testing

[Printed bracket](view/MarikoNode-73.html#PrintBracket) · [Exploded](view/MarikoNode-73.html#PrintExploded) · [Bolt and nut](view/MarikoNode-73.html#PrintBolt) · [Thread travel](view/MarikoNode-73.html#PrintThread) · [Plate and keys](view/MarikoNode-73.html#PrintPlate) · [Snap fit cutaway](view/MarikoNode-73.html#PrintSnap) · [Fitted GLB](view/MarikoNode-73-bracket-fit.glb)

Try the [bracket fit test](bracket-fit.md) before ordering the steel plate.
Start with the [trial thread](print/bracket-fit/trial.3mf), then print the
[full A1 mini kit](print/bracket-fit/kit.3mf) or the [individual STLs](stl/bracket-fit).
The printed bracket is for checking fit and removal only.

The [steel layout](fabrication/welded-bracket.svg) marks the four weld
centres separately from the 12 holes in the cut file. To check both holders
and package the two-page drawing, DXFs and bench kit from the repository
root, run the following with the sensor Python environment, `rsvg-convert`
and `pdfunite` installed.

```sh
python3 sensor/scripts/bracket_fit.py --check-only
python3 sensor/scripts/preview/fabricator.py ~/Downloads
```

### Full-length keeper pin

[Inspect the lock](view/MarikoNode-73.html#Lugs) · [Dimensioned pin drawing](fabrication/keeper-pin.svg) · [Inspect the cover](view/MarikoNode-73.html#Rim)

![One headed pin passing beneath both lower studs, with the plate hidden](images/compact-lugs.png)

Use one **metal** pin for both eyes. The trial drawing specifies a smooth
Ø6 × 150 mm shaft under a fixed Ø12 × 4 mm head, in 316 stainless.
The Ø3.5 mm cross-hole is centred 7 mm from the tip. It stays outside the
two bearing points. The head and closed shackle limit endwise movement.

1. Seat the case on all four studs and tighten the four clamp nuts evenly.
   Allow at least 154 mm clear beyond
   the antenna-side eye, plus space for your hand. Slide the pin from
   that end beneath **both** lower shanks and through both eyes.
2. Rotate the hole upright at the M8 end. Pass one Ø3 mm shackle leg
   through the pin and close the lock with the other leg beyond the tip.
   Confirm that neither end can pass back through its eye. Under uplift
   the eyes bear on the shaft, which bears under the studs.
3. To remove the case, support its weight, remove the padlock, pull
   the whole pin out towards the antennas, release both strips and lift clear.

The viewer uses the [ABUS 165/20 dimensions](https://www.abus.com/uk/abusproductsheet.pdf/203071/eng-GB#page=2)
with depth rounded up to 14 mm. The shackle has 9 mm of clear width and
21 mm of clear height. The modelled body extends 33 mm below the case
floor. Allow for movement. Verify opening travel, dial access and
clearance against the actual anchors. The Ø6 shaft has only 0.6 mm
nominal clearance below the lower M10 shanks. Check the complete fit
on a bench. Pin bending, shackle security and load capacity are untested.

### Vibration clamp

[Inspect the clamp](view/MarikoNode-73.html#Clamp) · [Fitting and measurement plan](vibration.md) · [Strip DXF](fabrication/pressure-strip.dxf) · [Mount GLB](view/MarikoNode-73-clamp.glb)

![Blue pressure strips and four adjustable nuts with the backing plate hidden](images/compact-clamp.png)

The compact assembly uses the welded layout and the same printed base. The strips
and nuts must be installed before the studs are fixed to the plate.
The existing keeper and padlock remain independent of the clamping force.
The test plan covers mounting play, board response and repeatable refitting.

### Bridge fixing options

[Inspect the bracket](view/MarikoNode-73.html#Bracket) · [Bracket GLB](view/MarikoNode-73-bracket.glb) · [Welded M10 plate DXF](fabrication/welded-plate.dxf) · [Tapped M6 plate DXF](fabrication/bridge-plate.dxf)

The **Bracket** view opens with the four nuts backed off 15 mm for clarity.
Choose **Fitted** or **Side view** for the working positions. The bracket
GLB includes only the fitted metalwork. **Lift** shows the case raised
after releasing the nuts by one turn. The strips stay with the plate.

Both flat plates have 12 Ø8.6 mm mounting holes, including the original
180 × 50 mm rectangle, a 120 × 50 mm rectangle, a vertical centre pair and
mid-height end holes. The case studs stay at 74 mm centres. See the
[hole coordinates and tool clearances](README.md#flat-plate-with-four-welded-bolts).
The shell simulation excludes the plate and its anchors.

![Two pressure strips and four gold nuts on the welded bracket](images/compact-bracket.png)

## Underside cable entries

[Standard floor](view/MarikoNode-73.html#Lens) · [Four membranes](view/MarikoNode-73.html#Entries) · [Solar lead to J1](view/MarikoNode-73.html#Wiring)

The four seats form a 30 × 114 mm rectangle centred on the radar.
The outward wall is continuous. With the radar axis as the origin,
+X points away from the bridge and +Y towards the antennas.

| Entry | X, Y (mm) | Standard base | Four-entry base |
| --- | --- | --- | --- |
| Solar, antenna end · outer side | +15, +57 | Open | Open |
| Spare, antenna end · bridge side | −15, +57 | Solid | Open |
| Spare, M8 end · outer side | +15, −57 | Solid | Open |
| Spare, M8 end · bridge side | −15, −57 | Solid | Open |

![Four floor membranes around the factory radar with the solar entry in gold](images/compact-entries.png)

Use [Entries → Inside](view/MarikoNode-73.html#EntryClearance) to inspect the
four seats beside the PCB posts. Each recess centre is 24.05 mm from its
nearest post centre. The 12.5 mm recess radius and 7 mm flared foot radius
leave 4.55 mm between their edges in plan.

![Four membrane seats and the flared PCB posts viewed from inside](images/compact-clearance.png)

Each Ø16.6 mm opening takes one [WISKA EMT 16 LG](https://www.wiska.com/en/30/pde/10062559/emt-16-lg.html)
membrane from below. The Ø25 mm recess on the inside leaves a flat 2 mm
seat. Leave unused pads solid. To add a sensor later, empty the case and
use the small underside centre mark to open only the required pad.
Remove burrs and check that the flange sits flat.

In New Zealand, [Mardag lists EMT16 individually](https://www.mardag.co.nz/product/membrane-push-in-gland-m16-2/).
Its [datasheet](https://www.mardag.co.nz/wp-content/uploads/2024/02/EMT16-DS.pdf)
identifies WISKA QUIXX EMT 16 LG, part **10062559**. Allow one per standard
base or four per four-entry base. [WISKA Australia](https://www.wiskaaustralia.com.au/contact.html)
is another contact for stock enquiries.

Route the solar cable down the outside, below the inlet, then up into
the membrane so water can drip off at the low point. Keep it clear of
the radar face. Feed the free end before fitting the PCB. Pass it between
the radar and the outer antenna-side post, then up beside the PCB to J1.
Check the actual bend radius, strain relief and seals before installation.

![Trial route from the floor around the board edge to J1, with the PCB hidden](images/compact-wiring.png)

## Wiring from above

![Open case with the M8 lead on the left and both antenna leads on the right](images/compact-access.png)

The M8 and both antenna centres remain 49.5 mm above the floor, **7.2 mm above the PCB top**.
The orange stubs show 10 mm of M8 lead and 12 mm of each antenna lead.
The nominal M8 barrel ends 11.8 mm from the pack. Check that the leads can turn
alongside it before securing the battery. The CAD checks allow an
8 mm diameter cable exit, an 18 mm nut recess and 24 mm clearance for each external coupling.
Check the actual cable bends, connector bodies and tool access on the bench.

1. Fit the intact radar through the floor from inside. Retain it from below.
   Bring its wire up beside the board before seating the PCB.
2. Seat the PCB on the four posts **before fitting the M8 and antenna
   sockets**. Their barrels extend about 3.5 mm over the board edges.
3. Feed the leads from outside. Fit the seals and nuts from the open top
   and attach the leads. Keep them clear of the gasket. Remove the sockets
   before lifting the board straight out.
4. Fit the battery last. The B14/B16 mounting pattern remains 75 × 97 mm
   with the PCB underside at 40.7 mm. The illustrated B16 pack and tape leave
   5 mm under the lid. **Leave that holder off for B14 tests** because it
   overlaps J6. Check the populated board and wiring before closing the lid.

![Section through the closed case and projecting factory radar](images/compact-section.png)

## Low-profile connector mounts

Inspect the [M8 pocket](view/MarikoNode-73.html#Ports) or the
[LoRa and Wi-Fi pockets](view/MarikoNode-73.html#RadioPorts). Use **Parts** to show the installed connectors.

![M8 seat and coupling clearance under the rim](images/compact-m8.png)

![LoRa and Wi-Fi seats under the rim](images/compact-antennas.png)

Each seating face stands 1 mm out from the nominal wall. The plastic between
the clamping faces is 2.4 mm thick. A 1 mm lip captures the hex and a
shallow cut under the rim lets a 24 mm coupling reach the lip.

| Fitting | Through hole | Hardware hex across corners | Pocket across flats | Lip diameter |
| --- | --- | --- | --- | --- |
| M8 | 8.4 mm | 11 mm | 10.13 mm | 14 mm |
| LoRa and Wi-Fi | 6.5 mm | 13 mm | 11.66 mm | 16 mm |

The M8 pocket allows 0.30 mm per flat after the first fit test. The antenna
pockets allow 0.20 mm per flat. The preview assumes 3 mm thick
external hexes and 6 mm of exposed M8 thread. Check the actual thread reach.

## Test prints and hardware

- [M8 socket test](print/compact-port-test.3mf) · [STL](stl/compact/compact-port-test.stl) · about 50 minutes and 10 g of PETG.
  Print upright on its foot. This is a section of the compact end wall
  including the upper rim. Fit the actual socket, seal and nut. Check
  that the hex holds, the plug can tighten fully without touching the
  plastic and the seal seats evenly. Inspect the bridge under the rim.
- [Antenna test](print/compact-antenna-test.3mf) · [STL](stl/compact/compact-antenna-test.stl) · about 50 minutes and 10 g of PETG.
  The same sample fits both antenna types. Try each pigtail and check
  that the antenna screws fully home and pivots clear of the rim.
- [Radar seat test](print/compact-seat-test.3mf) · [STL](stl/compact/compact-seat-test.stl) · about 34 minutes.
  Try the actual shoulder and threaded neck in the 49 mm hole through the
  4 mm floor. The model assumes a face gasket under the shoulder inside
  (49 mm ID, 52 mm OD, 1 mm compressed) and an 8 mm thick G1½ retaining
  nut outside. Check the narrow sealing surface, thread engagement and
  lens clearance with your parts. Leak-test the joint without electronics.
- [Slide test](print/compact-track-test.3mf) · [STL](stl/compact/compact-track-test.stl) · about 82 minutes.
  Check the unsupported bridge above the bolt head and slide fit. The case
  sits 4.4 mm higher on the same welded or tapped plate to retain 10 mm
  of material above the heads. Check the keeper and padlock on the full base.

The [DFRobot drawing](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_dimension_V1.1.pdf#page=2)
and [STEP model](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_stpfile_V1.0.zip)
provide the radar dimensions. The viewer simplifies the hardware. The seal,
load capacity and radar performance still need physical testing.

## Lid and seal

Print one [bevelled lid](print/compact-lid.3mf) ([STL](stl/compact/compact-lid.stl))
logo face down. Allow about 94 g of PETG and 3 h 12 min on the A1 mini.
**Print the lid and base as a pair.** The corner screws now sit
at X = ±54.25 mm and Y = ±76.25 mm from the case centre. The matching
16.8 mm rim radius keeps the screw recesses clear of the curved walls.
Use a 4 mm hollow tube for the seal. The [compact STL folder](stl/compact/)
includes the same [tree inlay](stl/compact/logo-inlay.stl) and
[root-fit sample](stl/compact/logo-root-fit.stl) as the Heltec router.
[Check the fit](README.md#recessed-lid-logo) at 100% scale and orient the
roots towards the bridge plate.

[Inspect the eight screws from below](view/MarikoNode-73.html#Fasteners) · [Inspect the gasket](view/MarikoNode-73.html#Seal) · [See a cross-section through a lid screw](images/compact-lid-section.png)

![Eight withdrawn screws and blind bosses around the gasket](images/compact-fasteners.png)

1. Use an M3 tap in the eight Ø2.65 mm lid pilots. Limit the depth to the
   7.5 mm blind holes. Each leaves 1.4 mm of plastic above it.
2. Seat the tube in the continuous 5.4 × 3.2 mm groove. Keep the eight
   drain channels along the outside of the rim clear. Each opens below
   the skirt and widens the gap from 0.5 to 2 mm at its centre.
3. Insert **eight M3 × 10** socket screws upwards through the base flange.
   Tighten opposing pairs gradually until the lid seats evenly. The screws
   engage 6.7 mm into the lid. Longer screws can pierce the top.
4. Before fitting electronics, place dry paper inside, fit the actual
   seals and fittings, and spray the closed case from above and the sides.
   Dry the exterior before opening. Check the paper and the inside edge
   of the gasket for moisture. This bench check does not establish an IP rating.

## Independent solar mount

[See the interlocks](view/MarikoNode-73.html#Joints) · [Inspect the slides](view/MarikoNode-73.html#Slides) · [Compare directions](view/MarikoNode-73.html#Solar)

![End shoes secured below the lid on the compact case](images/compact-slides.png)

The two keyed shoes transfer load into four receivers on the case walls.
The carrier underside sits 9 mm above the closed lid. Its support plane is
21 mm above the logo face. Its footprint is 160 × 176 mm. The [Voltaic P105](p105.md) fits
in a one-piece printed frame. Its underside slides onto two 78 mm
dovetails on the new tilt spacers. Two identical full-length rails secure the panel
without using its mounting holes. [See the fitting sequence](view/MarikoNode-73.html#P105).

![Slide-in P105 frame and two M3 release screws](images/compact-p105.png)

| Upper mount | A1 mini project | Mesh |
| --- | --- | --- |
| One-piece frame | [3MF](print/compact-p105-frame.3mf) | [STL](stl/compact/compact-p105-frame.stl) |
| Edge rail, print twice | [3MF](print/compact-p105-rail.3mf) | [STL](stl/compact/compact-p105-rail.stl) |

![Fit the same rail to each long edge](images/compact-p105-edge-rails.png)
![Slide the panel and both rails onto the frame together](images/compact-p105-slide-panel.png)

**Use the matching base and print the same shoe twice.** The four socket
centres are at X = ±38 mm. The outer edges stop 0.75 mm before the end
walls start to curve. Each 10 mm leg has a 7.6 mm key offset towards its closed stop.

The 6 mm green shelf clears the lid by 3 mm. It matches the upper lip
over its full 88 mm length and 17.8 mm depth. Both shoes are 8 mm shorter,
lowering the carrier, tilted supports and panel together. For a base with
76 mm socket spacing, print only the two revised shoes. The carrier,
locks and tilted supports still fit. Each shoe takes about 43 g of PETG
and 1 h 46 min on the A1 mini without supports. Check that the shelves
stay clear of the lid on the printed case before tightening the locks.

[Inspect the bare sockets](view/MarikoNode-73.html#Sockets)

![Inset sockets on the flat part of the end wall](images/compact-sockets.png)

M8 and LoRa stay at X = −20 and +20 mm respectively. Wi-Fi moves 1.75 mm
towards LoRa to X = −12.25 mm. All three stay at Z = 49.5 mm. Keep the
logo insert, bridge plate, ribbed carrier and P105 spacers. Check the socket spacing before using an older base.

| Print one of each | A1 mini project | Mesh |
| --- | --- | --- |
| Trial receiver | [3MF](print/compact-receiver-test.3mf) | [STL](stl/compact/compact-receiver-test.stl) |
| Trial key | [3MF](print/compact-key-test.3mf) | [STL](stl/compact/compact-key-test.stl) |
| Trial shoe lip | [3MF](print/compact-joint-shoe.3mf) | [STL](stl/compact/compact-joint-shoe.stl) |
| Trial carrier | [3MF](print/compact-joint-deck.3mf) | [STL](stl/compact/compact-joint-deck.stl) |
| Trial dovetail foot | [3MF](print/compact-joint-foot.3mf) | [STL](stl/compact/compact-joint-foot.stl) |
| Reversible end shoe, print twice | [3MF](print/compact-shoe.3mf) | [STL](stl/compact/compact-shoe.stl) |
| Ribbed carrier | [Carrier](print/compact-carrier.3mf) | [STL](stl/compact/compact-carrier.stl) |

The receiver and key samples use about 12 g combined. Tap the blind
Ø2.65 pilot M3. Slide the key in from the open end, with the wide end
inside the channel. Check the return lip, the sloping faces and the
M3 × 18 lock screw for fit without forcing. Check the steep lower
edge for curl or droop. The sample covers the front key only.

### Test the two upper joints

![Three interlocking printed samples with both M3 retainers](images/compact-joints.png)

Print the three **compact-joint** samples first. The new shoe sample uses about 11 g.
They reproduce a 32 mm length of each joint in its production print
orientation. The deck sample has one lock socket relocated along the
channel so both retainers fit in the short section. Both ends of each
sample are open. Only the full parts have travel stops.

1. Tap the Ø2.65 mm pilots M3 in the shoe and foot. Leave the larger
   carrier sockets smooth. Clear any strings and inspect both shoulders.
2. Slide the shelf under the hook and slide the foot into the dovetail.
   Align the ends and check that neither joint lifts straight off, even
   without its screw. Hold the pieces over the bench.
3. Fit an M3 × 18 horizontally through the shoe and an M3 × 16 vertically
   through the foot. Each tip must enter its socket without bottoming.
   Check that withdrawal is blocked and both joints slide out freely
   after fully removing both screws. Do not force a tight print.

### Bench assembly

1. Close and test the lid independently. Tap the two blind M3 solar
   socket pilots, the upper shoe pilots and the low-end foot pilots.
   Leave the carrier untapped. Print the carrier flat, ribs upwards.
2. Turn the second shoe 180° about the vertical axis. Start 10 mm outside
   the end wall with both keys 8.25 mm short of their seats. Move inward,
   then slide the **antenna shoe towards the bridge** and the **M8 shoe
   away from the bridge**. Each shoe has two legs that slide together.
   Fit one M3 × 18 through each lower locking leg into the case.
   Check the slide with your actual connectors. The nominal gap to the
   Ø24 mm Wi-Fi coupling envelope is 0.5 mm at the start of travel.
3. Keep the panel and cable out of the slide path. Feed the carrier
   towards the bridge from the open side, chamfered edges first.
   Both 88 mm lips must engage. Seat both stops, then fit one M3 × 18
   through the centre of each upper shoe into the carrier. The side
   pockets have vertical play so the lips engage before the shafts.
4. Print a matching pair of spacers on their broad faces. Each foot
   has a 102 mm dovetail. For an outward slope, feed both spacers from
   the open side towards the bridge. For either lateral slope, feed
   **both from the antenna end towards M8**. Use the same pair of side
   tracks for both directions and turn both spacers end-for-end to reverse
   the slope. Slide to both blind ends. Fit one M3 × 16 from above
   through each low foot into the corresponding smooth socket.
5. Facing the bridge, **Left** slopes to M8 and **Right** slopes to the
   antennas. Keep the P105 junction box outboard in all three positions.
6. Slide the empty frame over both upper dovetails. Fit one recessed
   **M3 × 16 into the top of each spacer**. [Inspect the frame locks](view/MarikoNode-73.html#FrameLocks).
   Fit the two edge rails to the panel, slide them onto the frame together
   and secure with two M3 × 12 side screws. See the [P105 guide](p105.md).

![Recessed screws between frame and spacers](images/compact-frame-locks.png)

### Service options

Support the assembly and disconnect the solar lead first. Free the cable
from its route or disconnect an external plug so it cannot pull on the seal.

- **Panel only** — undo both M3 × 12 side screws. Slide the panel and rails
  out together, leaving the frame on its supports.
- **Whole solar assembly** — remove the M3 × 18 from the centre of each
  upper shoe. Leave both lower M3 × 18 screws in place. Slide the carrier,
  supports, frame and panel 150 mm away from the bridge as a unit.
  Both shoes stay on the enclosure. [See removal](view/MarikoNode-73.html#Remove).

![Complete carrier withdrawn from both shoes](images/compact-solar-removal.png)

The upper assembly is a prototype. Retention, bolt preload, cyclic loads,
the actual supporting structure and the seal need physical checks. See
[the load study](strength.md) before assessing a site.

![Side slope towards M8](images/compact-side.png)

| Panel tilt | A1 mini project | Mesh |
| --- | --- | --- |
| 15° | [Print one](print/compact-beam-15.3mf) | [STL](stl/compact/compact-beam-15.stl) |
| 25° | [Print one](print/compact-beam.3mf) | [STL](stl/compact/compact-beam.stl) |
| 35° | [Print one](print/compact-beam-35.3mf) | [STL](stl/compact/compact-beam-35.stl) |

![Keyed supports seated in the carrier](images/compact-solar.png)


## Base options

The standard base leaves all three spare membrane pads solid. The four-entry
version needs membranes in all four holes.

| Membrane openings | LoRa and Wi-Fi | LoRa only |
| --- | --- | --- |
| Solar only | [3MF](print/compact.3mf) · [STL](stl/compact/compact.stl) | [3MF](print/compact-lora.3mf) · [STL](stl/compact/compact-lora.stl) |
| All four | [3MF](print/compact-four.3mf) · [STL](stl/compact/compact-four.stl) | [3MF](print/compact-lora-four.3mf) · [STL](stl/compact/compact-lora-four.stl) |

Open the 3MF as a project and slice for the A1 mini with the floor down.
The standard base estimate is 310 g of generic PETG and 11 h 57 min at
0.20 mm layers with a 0.4 mm nozzle and supports off. Inspect the track
ceilings, connector recesses and overhangs before assembly.

## Regenerate

Use the [shared build dependencies](README.md#rebuild) and the existing
[shared STLs](stl/shared/). The OpenSCAD entry point is [compact.scad](src/compact.scad).
Run from the repository root.

```sh
python3 sensor/scripts/p105.py
python3 sensor/scripts/compact.py
python3 sensor/scripts/compact.py --check-only
```

The reference mesh in view/Voltaic-P105-R7.glb comes from the manufacturer's
[R7 model](https://voltaicsystems.com/content/P105_3D.stp). Regenerate with
`python3 sensor/scripts/p105_step.py P105_3D.stp` using gmsh and networkx.
The import checks the exact STEP revision before using its solid order.

The 3MF projects are separate snapshots. Replace their meshes and reslice
after changing the geometry.

### H2S projects

After rebuilding the compact and RAK STLs, use the sensor environment with
SciPy, OpenSCAD and the Linux Bambu Studio Flatpak (tested with 2.9.2.62).
Set `OPENSCAD` if the executable is outside your path. Studio runs in a
temporary profile directory. To inspect the thicker webs in OpenSCAD,
set `asa_webs=true` in [compact_details.scad](src/compact_details.scad)
or pass `-D 'asa_webs=true'` when rendering [compact.scad](src/compact.scad).

```sh
python3 sensor/scripts/h2s.py --jobs 2
python3 sensor/scripts/h2s.py --check-only --jobs 2
sh sensor/scripts/preview/pack.sh --compact
```

The second command re-slices the saved projects, checks their meshes and
presets, measures bridge spans over the tree and samples the bolt stops
and narrow outer returns in all four bases.
The viewer uses the six checked H2S meshes in `stl/compact/h2s` and the
remaining shared parts in `stl/compact`. To refresh the viewer from the
committed meshes, run just the last command.

## Share the model

After rebuilding the viewer and checking the print projects, run
`python3 sensor/scripts/preview/share.py /tmp/marikonode-review`.
Keep the generated `index.html` and `MarikoNode-73-CAD.zip` together in the
same private web directory. The page opens the interactive model directly.
**Download CAD** includes all three panel angles, the print guide and editable
sources. Find the 26 H2S print projects in `H2S ASA` and the original A1 mini
projects in `Bambu Studio`. **GLB** saves the selected assembly for a separate 3D viewer.
