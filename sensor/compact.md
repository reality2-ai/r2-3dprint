# MarikoNode · 73 mm case for the intact DFRobot SEN0676

[Open the 3D viewer](view/MarikoNode-73.html) · [Structural tests](strength.md) · [Inspect the wiring](view/MarikoNode-73.html#Access) · [See the radar seat](view/MarikoNode-73.html#Socket) · [Download the assembly](view/MarikoNode-73.glb)

The closed case is 73 mm high, 18.1 mm shorter than the [bare-board version](README.md).
The factory lens projects 21.65 mm below the floor, giving **94.65 mm from lid to lens tip**
before adding the solar panel. The base prints flat with the radar removed.

![Complete case with 25° panel and both antennas](images/compact-assembled.png)

## Enclosure and bridge mount

The lid has a bevel around the flat logo face and a smaller bevel on the skirt.
The logo, gasket and fastening pattern stay the same. The shell has a chamfer
at the bed and flared feet on the four PCB posts. The rails have rounded edges
and curved transitions into the wall. The 10 mm roofs over the bolt heads are unchanged. Both lower eyes now
have 14 mm wide, 24 mm high roots. Their Ø7 bores run at Z = 7 mm,
0.5 mm higher than before.

### Printable bracket for bench testing

Try the [bracket fit test](bracket-fit.md) before ordering the steel plate.
Start with the [trial thread](print/bracket-fit/trial.3mf), then print the
[full A1 mini kit](print/bracket-fit/kit.3mf) or the [individual STLs](stl/bracket-fit).
The printed bracket is for checking fit and removal only.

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

## Wiring from above

![Open case with the M8 lead on the left and both antenna leads on the right](images/compact-access.png)

All three cable centres sit 49.5 mm above the floor, **7.2 mm above the PCB top**.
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

- [M8 socket test](print/compact-port-test.3mf) · [STL](stl/compact-port-test.stl) · about 48 minutes and 9 g of PETG.
  Print upright on its foot. This is a section of the compact end wall
  including the upper rim. Fit the actual socket, seal and nut. Check
  that the hex holds, the plug can tighten fully without touching the
  plastic and the seal seats evenly. Inspect the bridge under the rim.
- [Antenna test](print/compact-antenna-test.3mf) · [STL](stl/compact-antenna-test.stl) · about 48 minutes and 9 g of PETG.
  The same sample fits both antenna types. Try each pigtail and check
  that the antenna screws fully home and pivots clear of the rim.
- [Radar seat test](print/compact-seat-test.3mf) · [STL](stl/compact-seat-test.stl) · about 34 minutes.
  Try the actual shoulder and threaded neck in the 49 mm hole through the
  4 mm floor. The model assumes a face gasket under the shoulder inside
  (49 mm ID, 52 mm OD, 1 mm compressed) and an 8 mm thick G1½ retaining
  nut outside. Check the narrow sealing surface, thread engagement and
  lens clearance with your parts. Leak-test the joint without electronics.
- [Slide test](print/compact-track-test.3mf) · [STL](stl/compact-track-test.stl) · about 82 minutes.
  Check the unsupported bridge above the bolt head and slide fit. The case
  sits 4.4 mm higher on the same welded or tapped plate to retain 10 mm
  of material above the heads. Check the keeper and padlock on the full base.

The [DFRobot drawing](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_dimension_V1.1.pdf#page=2)
and [STEP model](https://dfimg.dfrobot.com/wiki/19280/SEN0676_80ghz-high-precision-liquid-level-detection-sensor_stpfile_V1.0.zip)
provide the radar dimensions. The viewer simplifies the hardware. The seal,
load capacity and radar performance still need physical testing.

## Independent solar mount

Print one [bevelled lid](print/compact-lid.3mf) ([STL](stl/compact-lid.stl))
logo face down. Reuse the existing router insert and tube gasket. The
earlier [lid](stl/lid.stl) still fits.

Use **eight M3 × 10** lid screws. The four perimeter screws come from below
and the four corner screws come from above into the original blind base
pilots. The solar supports no longer share the corner screws. Do not use
the former M3 × 16 screws in these holes.

[See the interlocks](view/MarikoNode-73.html#Joints) · [Inspect the slides](view/MarikoNode-73.html#Slides) · [Compare directions](view/MarikoNode-73.html#Solar)

![End shoes secured below the lid on the compact case](images/compact-slides.png)

The two keyed shoes transfer load into four receivers on the case walls.
The carrier sits above the lid, with its support plane 29 mm above the
logo face. Its footprint is 160 × 176 mm. The panel is still a trial
180 × 200 × 6 mm rectangle with a centred cable exit. The antenna and
M8 sockets have not moved. The assembly requires the revised compact
base with end sockets. Use both new shoes, the ribbed carrier and the keyed
spacers as a set. The previous lid, logo insert and plate still fit.

| Print one of each | A1 mini project | Mesh |
| --- | --- | --- |
| Trial receiver | [3MF](print/compact-receiver-test.3mf) | [STL](stl/compact-receiver-test.stl) |
| Trial key | [3MF](print/compact-key-test.3mf) | [STL](stl/compact-key-test.stl) |
| Trial shoe lip | [3MF](print/compact-joint-shoe.3mf) | [STL](stl/compact-joint-shoe.stl) |
| Trial carrier | [3MF](print/compact-joint-deck.3mf) | [STL](stl/compact-joint-deck.stl) |
| Trial dovetail foot | [3MF](print/compact-joint-foot.3mf) | [STL](stl/compact-joint-foot.stl) |
| Antenna end shoe | [3MF](print/compact-shoe.3mf) | [STL](stl/compact-shoe.stl) |
| M8 end shoe | [3MF](print/compact-shoe-m8.3mf) | [STL](stl/compact-shoe-m8.stl) |
| Ribbed carrier | [Carrier](print/compact-carrier.3mf) | [STL](stl/compact-carrier.stl) |

The receiver and key samples use about 14 g combined. Tap the blind
Ø2.65 pilot M3. Slide the key in from the open end, with the wide end
inside the channel. Check the return lip, the sloping faces and the
M3 × 18 lock screw for fit without forcing. Check the steep lower
edge for curl or droop. The sample covers the front key only.

### Test the two upper joints

![Three interlocking printed samples with both M3 retainers](images/compact-joints.png)

Print the three **compact-joint** samples first, about 30 g in total.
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

1. Close and test the lid independently. Tap the blind M3 base pilots
   outside the gasket, the upper shoe pilots and the low-end foot pilots.
   Leave the carrier untapped. Print the carrier flat, ribs upwards.
2. Fit one shoe to each end. With the locking leg furthest from the
   bridge, lower each shoe about 10 mm outside the end wall and 14.5 mm
   away from the bridge. Move inward, slide towards the bridge to the
   stops and secure each lower leg with an M3 × 18 into the case.
3. Keep the panel and cable out of the slide path. Feed the carrier
   towards the bridge from the open side, chamfered edges first.
   Both 97 mm lips must engage. Seat both stops, then fit one M3 × 18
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
   antennas. The side positions bring the long panel edge within 11 mm
   of the bridge plane on the welded plate, before clamp take-up, or 8 mm on the alternative tapped plate.
   Check actual protrusions and cable access. The viewer uses a 4 mm
   lead with a service loop under the carrier. Verify bend radius, strain
   relief and slack at the real panel exit before fixing the panel.
6. Confirm the actual threaded backing and use the 48 × 141 mm panel
   pattern with four M4 × 12 low heads from below only if the panel
   accepts 4 mm of thread. Keep screws clear of cells. Trial fit the driver.
   Reverse the sequence for service. The lid stays closed during panel changes.

The solar kit uses four M3 × 18 and two M3 × 16 retainers plus the four
panel screws. The former M4 × 25 and M4 × 20 bolts and eight captive nuts
are omitted. The M3 screws still resist forces along the rails.

The upper assembly is a prototype. Retention, bolt preload, cyclic loads,
the actual supporting structure and the seal need physical checks. See
[the load study](strength.md) before assessing a site.

![Side slope towards M8](images/compact-side.png)

| Panel tilt | A1 mini project | Mesh |
| --- | --- | --- |
| 15° | [Print one](print/compact-beam-15.3mf) | [STL](stl/compact-beam-15.stl) |
| 25° | [Print one](print/compact-beam.3mf) | [STL](stl/compact-beam.stl) |
| 35° | [Print one](print/compact-beam-35.3mf) | [STL](stl/compact-beam-35.stl) |

![Keyed supports seated in the carrier](images/compact-solar.png)


## Base options

The standard base leaves the two spare membrane pads solid. The three-entry
version needs membranes in all three holes.

| Membrane openings | LoRa and Wi-Fi | LoRa only |
| --- | --- | --- |
| Solar only | [3MF](print/compact.3mf) · [STL](stl/compact.stl) | [3MF](print/compact-lora.3mf) · [STL](stl/compact-lora.stl) |
| All three | [3MF](print/compact-three.3mf) · [STL](stl/compact-three.stl) | [3MF](print/compact-lora-three.3mf) · [STL](stl/compact-lora-three.stl) |

Open the 3MF as a project and slice for the A1 mini with the floor down.
The standard base estimate is 320 g of generic PETG and 12 h 22 min at
0.20 mm layers with a 0.4 mm nozzle and supports off. Inspect the track
ceilings, connector recesses and overhangs before assembly.

## Regenerate

Use the [shared build dependencies](README.md#rebuild) and the existing
shared STLs. The OpenSCAD entry point is [compact.scad](src/compact.scad).
Run from the repository root.

```sh
python3 sensor/scripts/compact.py
python3 sensor/scripts/compact.py --check-only
sh sensor/scripts/preview/pack.sh --compact
```

The 3MF projects are separate snapshots. Replace their meshes and reslice
after changing the geometry.

## Share the model

After rebuilding the viewer and checking the print projects, run
`python3 sensor/scripts/preview/share.py /tmp/marikonode-review`.
Keep the generated `index.html` and `MarikoNode-73-CAD.zip` together in the
same private web directory. The page opens the interactive model directly.
**Download CAD** includes all three panel angles, the print guide and editable
sources. **GLB** saves the selected assembly for a separate 3D viewer.
