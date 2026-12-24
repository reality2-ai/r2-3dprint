# MarikoNode · 73 mm case for the intact DFRobot SEN0676

> The bolted enclosure and its solar frame are archived. For clipped B14 and B16 builds, use the [current plate guide](../../../).

## Current R16 case

[View both side ports](view/MarikoNode-73.html#Ports) · [Assembly and seal checks](r16.md) · [Print list](bom.md)

For B14 use [base-b14](../../archive/sensor/bolted/print/h2s/r16/base-b14.3mf) with [B14 wiring](b14-inserts.md). For B16E2 start with the [H2S port sample](../../archive/sensor/bolted/print/h2s/r16/compact-port-test.3mf).
Use the [single solar entry base](../../archive/sensor/bolted/print/h2s/r16/compact.3mf) or [four open entries](../../archive/sensor/bolted/print/h2s/r16/compact-four.3mf).
See the [STL checklist](stl/) for the case, solar mount, pod and bench bracket.
Print two identical [clamp plates](stl/bracket-fit/clamp-plate.stl) for the bench bracket.
The lid, slides and panel carrier are shared. For the ordered B16E2 use the [Phoenix solar harness](r16.md#solar-through-the-floor).

For a flush logo, the [two-colour H2S lid](../../archive/sensor/bolted/print/h2s/r16/compact-lid-two-colour.3mf)
prints the tree first with one change to the lid colour. See the
[printing notes](../../archive/sensor/bolted/print/h2s/README.md#two-colour-lid-in-one-print).

### A3 vibration pod

[Direct RJ45 trial](view/MarikoNode-73.html#SlidePod) · [Cutaway](view/MarikoNode-73.html#PodOpen) · [Mounting and fit](a3.md)

### Fasteners and print projects

[Print and hardware quantities](bom.md)

Use **M3 × 10** for the eight lid screws and allow four more for the PCB.
Check screw head clearance on the populated board. Use **M3 × 16** for
all ten solar fasteners. Keep the longer screws away from the lid.

**Bambu Lab H2S** — [ASA print guide](../../archive/sensor/bolted/print/h2s/README.md) · [Nine fit samples](../../archive/sensor/bolted/print/h2s/fit-plate.3mf) · [Standard base](../../archive/sensor/bolted/print/h2s/r16/compact.3mf)

The viewer and H2S projects use [reinforced solar spacers, carrier and joint samples](stl/solar/).
A1 mini PETG projects for shared parts are linked below.

[Open the 3D viewer](view/MarikoNode-73.html) · [Structural tests](strength.md) · [Inspect the wiring](view/MarikoNode-73.html#Access) · [See the radar seat](view/MarikoNode-73.html#Socket) · [Download the assembly](view/MarikoNode-73.glb)

The closed case is 73 mm high.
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

![Printed test bracket with the A3 bench sleeve](images/compact-printed.png)

[Printed bracket](view/MarikoNode-73.html#PrintBracket) · [Exploded](view/MarikoNode-73.html#PrintExploded) · [Bolt and nut](view/MarikoNode-73.html#PrintBolt) · [Thread travel](view/MarikoNode-73.html#PrintThread) · [Screw into plate](view/MarikoNode-73.html#PrintPlate) · [Lock nut](view/MarikoNode-73.html#PrintJam) · [Thread section](view/MarikoNode-73.html#PrintSeat) · [Fitted GLB](view/MarikoNode-73-bracket-fit.glb)

Try the [bracket fit test](bracket-fit.md) before ordering the steel plate.
On H2S print [thread-trial](print/bracket-fit/h2s/thread-trial.3mf) then
[the one-piece plate kit](print/bracket-fit/h2s/bracket-16.3mf).
On A1 mini start with the [trial thread](print/bracket-fit/trial.3mf), then print the
[full A1 mini kit](print/bracket-fit/kit.3mf) or the [individual STLs](stl/bracket-fit).
The printed bracket is for checking fit and removal only.

The [steel layout](fabrication/welded-bracket.svg) marks the four weld
centres separately from the 12 holes in the cut file. To check both holders
and package the two-page drawing, DXFs and bench kit from the `parts/current` directory, run the following with the sensor Python environment, `rsvg-convert`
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
two bearing points. Use a padlock for security or a split pin for retention alone.

1. Seat the case on all four studs and tighten the four clamp nuts evenly.
   Allow 160 mm clear beyond
   the antenna-side eye, plus space for your hand. Slide the pin from
   that end beneath **both** lower shanks and through both eyes.
2. Rotate the hole upright at the service end. For the padlock shown, pass one
   Ø3 mm shackle leg through the pin and close the lock beyond the tip.
   Alternatively, insert a 3.2 × 16 mm 316 stainless split pin from above
   and spread its legs below the shaft. Keep the ends clear of the eye.
   Confirm that neither end can pass back through its eye. Under uplift
   the eyes bear on the shaft, which bears under the studs.
3. To remove the case, support its weight, remove the padlock or split pin, pull
   the whole pin out towards the antennas, release both strips and lift clear.
   Replace the split pin each time. Check for play and rattling on the bench
   as the Ø3.5 mm hole is oversize for a nominal 3.2 mm split pin.

The viewer uses the [ABUS 165/20 dimensions](https://www.abus.com/uk/abusproductsheet.pdf/203071/eng-GB#page=2)
with depth rounded up to 14 mm. The shackle has 9 mm of clear width and
21 mm of clear height. The modelled body extends 33 mm below the case
floor. Allow for movement. Verify opening travel, dial access and
clearance against the actual anchors. The Ø6 shaft has only 0.6 mm
nominal clearance below the lower M10 shanks. Check the complete fit
on a bench. Pin bending, shackle security and load capacity are untested.

### Vibration clamp

[Inspect the clamp](view/MarikoNode-73.html#Mount) · [Fitting and measurement plan](vibration.md) · [Strip DXF](fabrication/pressure-strip.dxf) · [Mount GLB](view/MarikoNode-73-clamp.glb)

![Blue pressure strips and four adjustable nuts with the backing plate hidden](images/compact-clamp.png)

The compact assembly uses the welded layout and the same printed base. The strips
and nuts must be installed before the studs are fixed to the plate.
The keeper and its retainer remain independent of the clamping force.
The test plan covers mounting play, board response and repeatable refitting.

### Bridge fixing options

[Inspect the bracket](view/MarikoNode-73.html#Bracket) · [Bracket GLB](view/MarikoNode-73-bracket.glb) · [Welded M10 plate DXF](fabrication/welded-plate.dxf) · [Tapped M6 plate DXF](fabrication/bridge-plate.dxf)

Choose **Main → Mount** to inspect the plate. Select **B16** to see the
A3 pod. The bracket GLB includes only the fitted metalwork. Release the
nuts by one turn before lifting the case. The strips stay with the plate.

Both flat plates have 12 Ø8.6 mm mounting holes, including the original
180 × 50 mm rectangle, a 120 × 50 mm rectangle, a vertical centre pair and
mid-height end holes. The welded studs have 75 mm horizontal and 30 mm vertical centres.
The [A3 pod](a3.md) uses four additional M3 taps at X90 and 120,
Y15 and 65 from the lower left. Leave both X105 anchor holes unused with the pod. See the
[hole coordinates and tool clearances](README.md#flat-plate-with-four-welded-bolts).
The shell simulation excludes the plate and its anchors.

![Two clamp plates and four hex heads on the welded bracket](images/compact-bracket.png)

## Underside cable entries

The current [R16 case](r16.md) uses a [PG7 solar gland](view/MarikoNode-73.html#SolarGland).
Feed the bare end of the P105 cable directly through the gland to J18. Open spare entries only when needed.

![PG7 and P105 cable in the R16 floor section](images/compact-solar-gland.png)

> **B16E1 solar wiring** — Use **J18** for one Voltaic P105 or P110
> with bare leads. **Never connect the panel to J1.** J1 is reserved
> for the original 5 V lid.

[Standard floor](view/MarikoNode-73.html#Lens) · [PG7 detail](view/MarikoNode-73.html#PG7) · [Four entries](view/MarikoNode-73.html#Entries) · [R16 wiring to J18](view/MarikoNode-73.html#Wiring)

The four seats form a 30 × 114 mm rectangle centred on the radar.
The outward wall is continuous. With the radar axis as the origin,
+X points away from the bridge and +Y towards the antennas.

| Entry | X, Y (mm) | Standard base | Four-entry base |
| --- | --- | --- | --- |
| Solar, antenna end · outer side | +15, +57 | Open | Open |
| Spare, antenna end · bridge side | −15, +57 | Solid | Open |
| Spare, service end · outer side | +15, −57 | Solid | Open |
| Spare, service end · bridge side | −15, −57 | Solid | Open |

![Optional four-gland floor around the factory radar with all four glands fitted](images/compact-entries.png)

Use [Entries → Inside](view/MarikoNode-73.html#EntryClearance) to inspect the
four seats beside the PCB posts. Each recess centre is 24.05 mm from its
nearest post centre. The 12.5 mm recess radius and 7 mm flared foot radius
leave 4.55 mm between their edges in plan.

![Four PG7 locknuts and the flared PCB posts viewed from inside](images/compact-clearance.png)

Use one [Jaycar HP0720](https://www.jaycar.co.nz/3-6-5mm-dia-waterproof-cable-glands-pack-of-2/p/HP0720) per active cable. One pack contains two glands.
Measure the round jacket where the cap grips it. It must be 3–6.5 mm across.
The model uses a Ø3.2 mm P105 lead. Confirm the actual gland seals
against the intact jacket and grips it under a gentle pull.

![PG7 detail with compression cap, body, washer and locknut](images/compact-pg7.png)

**Test the actual fitting before printing the case.** The PG7 dimensions are
provisional. Jaycar does not specify a panel cutout or thread length.
Print the [H2S ASA](../../archive/sensor/bolted/print/h2s/compact-gland-test.3mf) or
[A1 mini PETG](../../archive/sensor/bolted/print/compact-gland-test.3mf) [test strip](stl/fit-tests/gland-test.stl).
Start with the middle Ø12.8 mm hole. The others are Ø12.4 and Ø13.2 mm.
Each reproduces the Ø25 mm inside recess and 2 mm floor seat. Check the
barrel slips through, the outside washer covers the hole and the inside
locknut engages fully. The model assumes a 7 mm thread, a 1 mm compressed
washer and a 3.5 mm thick nut with 16 mm flats. Check these against the pack.
If needed, adjust pg7_bore in src/ports.scad and regenerate before printing.

Fit the gland from below with a suitable sealing washer against the flat
underside. Tighten the locknut before installing the PCB. Leave unused
pads solid. To add a cable later, empty the enclosure, drill a marked
pad to the verified diameter and deburr. Seal every unused open hole
with a suitable blanking plug. Leak-test the empty enclosure with the
actual cables installed. The complete case has no verified IP rating.

### External solar connection

Use the panel's own bare-ended lead. Form a drip loop below the inlet
clear of the radar face. Feed the free end up through the gland
before fitting the PCB. Seal on the intact round jacket. Check polarity
and insulation before connecting the conductors to **J18 at the top edge
of the board**. Pin 1 is GND and pin 2 is PV_RAW (positive). Check the
actual route, bend radius and strain relief at J18. The P110 requires a
separate panel mount.

## Wiring from above

The R16 case uses USB-C and the A3 socket at the service end.
See the [assembly order](r16.md) before fitting the antenna hardware.
The P105 conductors run up the board edge to the fixed J18 screw terminal.

![Y31 solar terminal with two slotted screws](images/compact-j18.png)

![Solar harness to J18](images/compact-wiring.png)
![R16 board with cover and battery removed](images/compact-access.png)

Seat the PCB before fitting the antennas. Remove the antenna hardware
before lifting the board. Fit the battery last and check the populated
board and wire bends before closing the lid. Keep the illustrated B16
holder off B14 test boards because it overlaps J6.

![Section through the closed case and projecting factory radar](images/compact-section.png)

## Low-profile connector mounts

Inspect the [R16 USB-C and A3 sockets](view/MarikoNode-73.html#Ports) or the
[LoRa and Wi-Fi seats](view/MarikoNode-73.html#RadioPorts). Use **Parts** to show the fitted connectors.

The USB-C port has an 11.4 mm round opening for the 11 mm threaded
barrel of the [ePartners GA8005-1](https://epartners.co.nz/products/usb-socket-with-lead-type-c-waterproof). For an earlier 15.85 mm D opening,
use the [stepped reducer](keyed/upgrades/#usb-c-retrofit). The B16 RJ45 flat stays in place.
Both service fittings clamp a 2.7 mm wall. The outer seats sit flush at
the lower edge with a shallow transition into the tapered wall above.
B14 keeps a solid wall in the RJ45 position.

### Antenna seats

The 6.5 mm LoRa and Wi-Fi holes have smooth clamping faces on both
sides of a 2.4 mm wall. The outer seat is cut into the tapered wall.
The Ø25 recess has a rounded crown with 30° tangents across the wall and a 45° ramp through the depth of the rim. Check for loose strands at the crown after printing. Either side can take the nut. Hold the opposite fitting while
tightening to avoid twisting the coax. Check the seal, available thread
and that the antenna screws fully home. The model checks an 18 mm
washer on either face and a 24 mm coupling from 1 mm beyond the face.

## Test prints and hardware

- [USB-C and A3 socket test](../../archive/sensor/bolted/print/h2s/r16/compact-port-test.3mf) · [STL](stl/case/port-test.stl) · about 65 minutes and 8 g of ASA.
  Check the RJ45 flat, USB bore, seals, nuts, plug and tool access on both ports.
- [Antenna test](../../archive/sensor/bolted/print/compact-antenna-test.3mf) · [STL](stl/fit-tests/antenna-test.stl) · about 50 minutes and 10 g of PETG.
  The same sample fits both antenna types. Try each pigtail and check
  that the antenna screws fully home and pivots clear of the rim.
- [Radar seat test](../../archive/sensor/bolted/print/compact-seat-test.3mf) · [STL](stl/fit-tests/seat-test.stl) · about 34 minutes.
  Try the actual shoulder and threaded neck in the 49 mm hole through the
  4 mm floor. The model assumes a face gasket under the shoulder inside
  (49 mm ID, 52 mm OD, 1 mm compressed) and an 8 mm thick G1½ retaining
  nut outside. Check the narrow sealing surface, thread engagement and
  lens clearance with your parts. Leak-test the joint without electronics.
- [Slide test](print/compact-track-test.3mf) · [STL](stl/fit-tests/track-test.stl) · about 82 minutes.
  The common B14, B16 and RAK tracks taper at 60° to an 11.6 mm flat for a
  16 mm AF M10 head with one flat up. The 45° sides of the shaft slot end in a 5.6 mm flat,
  leaving a [2.4 mm retaining lip](view/MarikoNode-73.html#Tracks) above
  the shank. The nominal Ø10 mm shank has 0.6 mm clearance at the top.
  Check that the head bears on the roof and the shank stays clear.
  Check for sag and full bearing with the [H2S ASA trial](../../archive/sensor/bolted/print/h2s/plates/Track-and-ports.3mf).
  The case
  sits 5.4 mm higher on the welded or tapped plate to retain 10 mm
  of material above the heads. Check the keeper and padlock on the full base.

The [DFRobot drawing](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_dimension_V1.1.pdf#page=2)
and [STEP model](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_stpfile_V1.0.zip)
provide the radar dimensions. The viewer simplifies the hardware. The seal,
load capacity and radar performance still need physical testing.

## Lid and seal

Print one [bevelled lid](../../archive/sensor/bolted/print/compact-lid.3mf) ([STL](stl/case/lid.stl))
logo face down. Allow about 94 g of PETG and 3 h 12 min on the A1 mini.
**Print the lid and base as a pair.** The corner screws now sit
at X = ±54.25 mm and Y = ±76.25 mm from the case centre. The matching
16.8 mm rim radius keeps the screw recesses clear of the curved walls.
Use 4 mm OD, 2 mm ID silicone tube. Fit the [flat joiner](stl/case/gasket-joiner.stl) on a straight run, 6 mm inside each end. Keep the broad faces parallel to the lid. The 12 × 2.5 × 1 mm insert leaves a nominal 0.2 mm compression allowance between the tube walls in the 3.2 mm closed groove. Check the joint and leak-test before fitting electronics. See the [fit trials](test/gasket-joiner.scad). The [compact STL folder](stl/)
includes the same [tree inlay](stl/case/logo-inlay.stl) and
[root-fit sample](stl/case/logo-root-fit.stl) as the Heltec router.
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
| One-piece frame | [3MF](../../archive/sensor/bolted/print/compact-p105-frame.3mf) | [STL](stl/solar/p105-frame.stl) |
| Edge rail, print twice | [3MF](../../archive/sensor/bolted/print/compact-p105-rail.3mf) | [STL](stl/solar/p105-rail.stl) |

![Fit the same rail to each long edge](images/compact-p105-edge-rails.png)
![Slide the panel and both rails onto the frame together](images/compact-p105-slide-panel.png)

**Use the matching base and print the same shoe twice.** The four socket
centres are at X = ±38 mm. The outer edges stop 0.75 mm before the end
walls start to curve. Each 10 mm leg has a 7.6 mm key offset towards its closed stop.

The 6 mm green shelf clears the lid by 3 mm. It matches the upper lip
over its full 88 mm length and 17.8 mm depth. Use both recessed shoes
and the marked P105 frame with the 76 mm socket spacing. The carrier
and tilted supports still fit. Each shoe takes about 43 g of PETG
and 1 h 46 min on the A1 mini without supports. Check that the shelves
stay clear of the lid on the printed case before tightening the locks.

[Inspect the bare sockets](view/MarikoNode-73.html#Sockets)

![Inset sockets on the flat part of the end wall](images/compact-sockets.png)

The antenna centres are at X = +20 mm (LoRa) and X = −12.25 mm (Wi-Fi),
both at Z = 49.5 mm. See the [service port drawing dimensions](r16.md).

| Print one of each | A1 mini project | Mesh |
| --- | --- | --- |
| Trial receiver | [3MF](../../archive/sensor/bolted/print/compact-receiver-test.3mf) | [STL](stl/fit-tests/receiver-test.stl) |
| Trial key | [3MF](../../archive/sensor/bolted/print/compact-key-test.3mf) | [STL](stl/fit-tests/key-test.stl) |
| Trial shoe lip | [3MF](../../archive/sensor/bolted/print/compact-joint-shoe.3mf) | [STL](stl/fit-tests/joint-shoe.stl) |
| Trial carrier | [3MF](../../archive/sensor/bolted/print/compact-joint-deck.3mf) | [STL](stl/fit-tests/a1-mini/joint-deck.stl) |
| Trial dovetail foot | [3MF](../../archive/sensor/bolted/print/compact-joint-foot.3mf) | [STL](stl/fit-tests/a1-mini/joint-foot.stl) |
| Reversible end shoe, print twice | [3MF](../../archive/sensor/bolted/print/compact-shoe.3mf) | [STL](stl/solar/shoe.stl) |
| Ribbed carrier | [Carrier](../../archive/sensor/bolted/print/compact-carrier.3mf) | [STL](stl/solar/a1-mini/carrier.stl) |

The receiver and key samples use about 12 g combined. Tap the blind
Ø2.65 pilot M3. Slide the key in from the open end, with the wide end
inside the channel. Check the return lip, the sloping faces and the
M3 × 16 lock screw for fit without forcing. Check the steep lower
edge for curl or droop. The sample covers the front key only.

### Test the two upper joints

![Three interlocking printed samples with both M3 retainers](images/compact-joints.png)

**Already printed the carrier?** Slide the new 32 mm foot sample through each
track by hand, without a screw. Use the [H2S ASA foot](../../archive/sensor/bolted/print/h2s/compact-joint-foot.3mf)
or the [A1 mini PETG foot](../../archive/sensor/bolted/print/compact-joint-foot.3mf) in the same material
as the planned risers. The 12.4 mm key leaves a nominal 0.2 mm per side.
Check for first-layer flare and try the full 102 mm key before printing a pair.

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
3. Fit two M3 × 16 screws, one horizontally through the shoe and one vertically
   through the foot. Each tip must enter its socket without bottoming.
   Check that withdrawal is blocked and both joints slide out freely
   after fully removing both screws. Do not force a tight print.

### Bench assembly

Use the shoes with two 2 mm head recesses and the P105 frame marked
M3x16 underneath. Each shoe's lower recess allows 1 mm of vertical travel.
Keep the screw heads clear of the recess edges while seating the slides.

1. Close and test the lid independently. Tap the two blind M3 solar
   socket pilots, the upper shoe pilots and the low-end foot pilots.
   Leave the carrier untapped. Print the carrier flat, ribs upwards.
2. Turn the second shoe 180° about the vertical axis. Start 10 mm outside
   the end wall with both keys 8.25 mm short of their seats. Move inward,
   then slide the **antenna shoe towards the bridge** and the **service shoe
   away from the bridge**. Each shoe has two legs that slide together.
   Fit one M3 × 16 through each lower locking leg into the case.
   Check the slide with your actual connectors. The nominal gap to the
   Ø24 mm Wi-Fi coupling envelope is 0.5 mm at the start of travel.
3. Keep the panel and cable out of the slide path. Feed the carrier
   towards the bridge from the open side, chamfered edges first.
   Both 88 mm lips must engage. Seat both stops, then fit one M3 × 16
   through the centre of each upper shoe into the carrier. The side
   pockets have vertical play so the lips engage before the shafts.
4. Print a matching pair of spacers on their broad faces. Each foot
   has a 102 mm dovetail. For an outward slope, feed both spacers from
   the open side towards the bridge. For either lateral slope, feed
   **both from the antenna end towards the service ports**. Use the same pair of side
   tracks for both directions and turn both spacers end-for-end to reverse
   the slope. Slide to both blind ends. Fit one M3 × 16 from above
   through each low foot into the corresponding smooth socket.
5. Facing the bridge, **Left** slopes to the service ports and **Right** slopes to the
   antennas. Keep the P105 junction box outboard in all three positions.
6. Slide the empty frame over both upper dovetails. Fit one recessed
   **M3 × 16 into the top of each spacer**. [Inspect the frame locks](view/MarikoNode-73.html#FrameLocks).
   Fit the two edge rails to the panel, slide them onto the frame together
   and secure with two M3 × 16 side screws. See the [P105 guide](p105.md).

![Recessed screws between frame and spacers](images/compact-frame-locks.png)

### Service options

Support the assembly and isolate power. Allow enough cable slack to lift the
lid. Release both conductors at J18, undo the strain relief, loosen the
floor gland and withdraw the cable before sliding the panel free.

- **Panel only** — undo both M3 × 16 side screws. Slide the panel and rails
  out together, leaving the frame on its supports.
- **Whole solar assembly** — remove the M3 × 16 from the centre of each
  upper shoe. Leave both lower M3 × 16 screws in place. Slide the carrier,
  supports, frame and panel 150 mm away from the bridge as a unit.
  Both shoes stay on the enclosure. [See removal](view/MarikoNode-73.html#Remove).

![Complete carrier withdrawn from both shoes](images/compact-solar-removal.png)

The upper assembly is a prototype. Retention, bolt preload, cyclic loads,
the actual supporting structure and the seal need physical checks. See
[the load study](strength.md) before assessing a site.

![Side slope towards service ports](images/compact-side.png)

| Panel tilt | A1 mini project | Mesh |
| --- | --- | --- |
| 15° | [Print twice](../../archive/sensor/bolted/print/compact-beam-15.3mf) | [STL](stl/solar/a1-mini/beam-15.stl) |
| 25° | [Print twice](../../archive/sensor/bolted/print/compact-beam.3mf) | [STL](stl/solar/a1-mini/beam.stl) |
| 45° | [Print twice](../../archive/sensor/bolted/print/compact-beam-45.3mf) | [STL](stl/solar/a1-mini/beam-45.stl) |

![Keyed supports seated in the carrier](images/compact-solar.png)


## Base options

The standard base leaves all three spare pads solid. The four-entry
version needs cables in all four glands or sealed blanks.

| Base | H2S ASA | STL |
| --- | --- | --- |
| B14, USB-C and LoRa | [3MF](../../archive/sensor/bolted/print/h2s/r16/base-b14.3mf) | [base-b14.stl](stl/case/base-b14.stl) |
| B16E2, solar only | [3MF](../../archive/sensor/bolted/print/h2s/r16/compact.3mf) | [base.stl](stl/case/base.stl) |
| B16E2, all four | [3MF](../../archive/sensor/bolted/print/h2s/r16/compact-four.3mf) | [base-four.stl](stl/case/base-four.stl) |

Both B16E2 versions have USB-C, a vibration sensor port and two antenna positions.
Print with the floor down.

## Regenerate

Use the [shared build dependencies](README.md#rebuild) and the existing
[shared STLs](stl/shared/). The OpenSCAD entry point is [sensor_box.scad](src/sensor_box.scad).
Run from the `parts/current` directory.

```sh
python3 sensor/scripts/p105.py
python3 sensor/scripts/compact.py
python3 sensor/scripts/compact.py --check-only
python3 sensor/scripts/r16_case.py --check-only
```

The compact builder exports the bases and port sample to `sensor/stl/case/` alongside the lid.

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
or pass `-D 'asa_webs=true'` when rendering [sensor_box.scad](src/sensor_box.scad).

```sh
python3 sensor/scripts/h2s.py --jobs 2
python3 sensor/scripts/h2s.py --check-only --jobs 2
sh sensor/scripts/preview/pack.sh
```

The second command re-slices the saved projects, checks their meshes and
presets, measures bridge spans over the tree and samples the bolt stops
and narrow outer returns in both R16 bases.
The viewer uses the reinforced H2S meshes in `stl/solar` and `stl/fit-tests`. To refresh the viewer from the
committed meshes, run just the last command.

## Share the model

After rebuilding the viewer and checking the print projects, run
`python3 sensor/scripts/preview/share.py /tmp/marikonode-review`.
Publish the generated `index.html` in the private review directory. The viewer
is self-contained and has no download controls. The separate local
`MarikoNode-73-CAD.zip` includes all three panel angles, print guides and
editable sources. Find the H2S projects in `H2S ASA` and the A1 mini projects
in `Bambu Studio`.

For a walkthrough, build the [presentation viewer](scripts/preview/showcase/README.md)
from the same fitted B16 GLB. Its single HTML file includes the interactive
assembly, feature views, exploded view and a weathered bridge scene. Publish
it in a separate directory. Refresh both viewers and any precompressed copies
when the fitted model changes.
