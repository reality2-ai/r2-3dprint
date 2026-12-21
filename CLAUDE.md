# Mariko Earthgrids & Reality2 Device Cases

Parametric OpenSCAD enclosures for Mariko Earthgrids field devices, branded with the Reality2 network hallmark. This repository hosts designs for multiple devices.

**Repository:** https://github.com/reality2-ai/r2-3dprint

## Print projects and source paths

Open the H2S or A1 mini 3MF in the repository root. See README.md for plate choices.
The device paths and build commands below use `parts/current/` as their working directory.
Historical prototypes are under `parts/archive/` and unfinished studies under `parts/working/`.

## Project Structure

```
r2-3dprint/
├── branding/           # Shared branding assets (logos, images)
├── xiao/              # Xiao + LoRa device case
│   ├── src/          # Source SCAD files
│   ├── test/         # Test and preview scenes
│   ├── stl/          # Ready-to-print exports
│   ├── scripts/      # Verification tools
│   ├── images/       # Device-specific renders
│   └── README.md     # Device-specific documentation
├── CLAUDE.md         # This file - overall project context
└── README.md         # Multi-device overview
```

## Devices

### Xiao + LoRa Phone-Mount Case

Located in `xiao/` - parametric enclosure for Seeed Xiao + LoRa board.

**Key files:**
- `xiao/src/xiao_case.scad` — the design. All parameters at top.
- `xiao/src/mariko_logo_traced.scad` — REQUIRED dependency (traced logo polygons).
- `xiao/scripts/check_fit.py` — snap-fit interference test.
- `xiao/test/interference.scad`, `xiao/test/seated.scad` — test/preview scenes.

**Non-negotiable invariants:**
1. **Run `cd xiao && python3 scripts/check_fit.py` after ANY geometry change, before exporting STLs.** closed ≈ 0 mm³ AND lifted > 2 mm³ or the lid is broken.
2. `LID_Z0` in check_fit.py must equal `outer_h - seat - lid_h` (currently 11.4). Update it if any height parameter changes.
3. The case mounts INVERTED: print-floor = visible outer face; rim/lid face the phone. Therefore: floor face carries ALL branding, must stay unbroken (no cuts through it), and bottom-face marks can only be DEBOSSED (recessed).
4. Asymmetric bottom-face graphics (the tree) are MIRRORED in the model so they read correctly after the installation flip.
5. Feature-size floor: nothing (stroke or gap) below ~0.45 mm — 0.4 nozzle.
6. Everything prints flat, cavity-up, no supports.

**Geometry architecture:**
- Channel follows `ch_px(t) = ant_curve·sin(360t/L)·sin(180t/L)` — an S-curve with zero slope at both ends.
- Channel width = box width (~21mm), split by central divider into two 8mm lanes.
- Outer solid = single 2D `outline()` extruded with smooth quarter-round top rim.
- Six snap clips: 2 box + 4 channel.
- Closed-position interference of ~0.17 mm³ at channel clip corners is KNOWN and fine.

**Tuning knobs:**
- Snap tightness: `tol` (0.3), `snap_depth` (0.7).
- USB window: `usb_w` 12.6 / `usb_h` 7.0 / `usb_z0` 3.0.
- Meander drama: `ant_curve` (5). Branding: `deboss` (0.4), `wave_*`, `hex_R` (4.2), `r2_*`.

### Router enclosure geometry checks

The router source is `router/src/router_case.scad`; run
`cd router && python3 scripts/build.py` after geometry changes. It exports and
validates the base, matching lid, and HDMI, SD and USB covers. Keep all five
parts connected and watertight, the closed-lid USB insertion paths clear, and
the internal DFR1195 cable plus optional nano Wi-Fi dongle clear of the shell.
Intentional cover spring preload is allowed only within the explicit contact
masks; each cover also has its own contact and retention checks.
PLA cover fingers previously broke at the face. Their roots now have an inward
1.2 mm fillet and 0.4 mm embed into the face; side hooks project 0.45 mm. Preserve
clearance around the thin spring arms. Physical PETG strength testing is pending.

The USB pair nearest Ethernet is external, with one removable cover. The pair
furthest from Ethernet stays internal: DFR1195 above, optional nano Wi-Fi below.
Board mounts are unchanged from the case the user has used with Pi 2B and Pi 3.
The USB access revision needs a new base and matching lid; see `router/README.md`
for dimensions, assumptions and physical checks still required.
The lid carries only the original Mariko tree, recessed 0.4 mm into the top
face with 2 mm of plastic beneath it. Use the shared traced artwork without
mirroring; do not restore the wording or Reality2 mark.

### Heltec router variant

`router-heltec/` is independent of `router/`. Run its `scripts/build.py` after
geometry changes and keep all nine exports connected and watertight. Preserve
the latest Pi mounting positions, external/internal USB split, HDMI/SD/power and
Ethernet access, reinforced covers and recessed Mariko tree. The build compares
unchanged mounts, SD cover and clip design with the original variant. The
Heltec-only alignment revision puts HDMI and power bottoms at Z=7.4 mm and
Ethernet/USB bottoms/tops at Z=6.4/28.4 mm. Keep the power/HDMI web at 3 mm
and HDMI at 22.8 × 12.6 mm. The user found the 12.5 mm USB opening too small for
a measured 15 mm plug: remove the Ethernet/USB divider and extend the USB end
2 mm towards the corner, to Y=42.25. The joined opening is Y=6.25..42.25,
36 × 22 mm. Keep socket centres fixed; check two 16 mm-wide USB housings.
The new USB cover fills Y=24.75..42.25 plus its corner flange, leaving Ethernet
accessible. It has three hooked fingers (top, bottom and corner), no Ethernet
finger/flange, and 0.6 mm corner flange to clear the stepped wall. Preserve the
22 mm HDMI and 18 mm Ethernet plug envelopes, with at least 0.25 mm clearance.
Verify the actual continuous wall void and each of the three USB hooks.
Antenna bores use
128 segments, verified on the actual void through the reinforced panel; this
addresses CAD faceting, not print-process ovality. Do not apply these changes
to the DFR1195 router unless requested.
The USB cover uses 8 mm end fingers; the build probes clear channels between
the roots and the open Ethernet edge. The individual finger/root profile is
identical to the original, with matching three-sided spring-contact masks.

Use the user-confirmed screen cover 33 × 18.6 mm, PCB underside-to-screen height
7.1 mm, GPS PCB 18 × 16 mm, total GPS thickness 7 mm and approximately 38 mm
extension from the Heltec end. The factory display cover stays fitted. Retain
by the PCB, without clamping the glass. USB-C plug height drives both cradle
height and the lid relief. The user measured USB-C thickness at about 6.5 mm
and requested a deeper pocket: 1.35 mm deep with a minimum 1.05 mm roof. This
raises the cradle seat by 0.9 mm, leaving the display 0.3 mm below the lid top
and 0.3 mm nominal clearance above a centred plug. Update both lid variants
and the cradle together; retain the tighter PETG arms. GPS antenna
faces upward in a removable tray, retained by a screw-on bridge. Both rear
antenna positions are symmetrical, X=28/112 and Z=20, with independent hole sizes.
Their 4 mm reinforcement pads transition from the 2.4 mm wall with 45° underside
ramps: 1.6 mm inward growth over Z=9.4..11 mm. Preserve the flat washer/nut seats
and circular bores; the ramps address the pad's hanging lower ledge, not bore sag.
The source uses simplified envelopes; physical fit, spring durability, antenna
routing and thermal validation remain necessary. See its README and
`references/dimensions.json` for measured versus provisional dimensions.
The user's second PETG trial found the tightened cradle still loose. Its
2.0 mm-thick arms now have 0.2 mm nominal PCB-edge preload per side: faces 25.0 mm
apart for the 25.4 mm board. Keep the lower arms outside the headers; the
45° neck moves inward only above the PCB underside. Hook overlap is 0.8 mm
relaxed, 0.6 mm after nominal deflection, with 0.05 mm lift clearance.
Only the explicit PCB-edge masks may contain relaxed spring interference.
Check all four seated contacts and individual retention at 0.2 and 0.6 mm
lift, shifting tips outward by the nominal preload so squeeze alone cannot
count as hook retention. This proxy does not simulate spring force.
The cradle's clip undersides still slope at 45°.
The rear support-post connector reliefs continue through the top, leaving
C-shaped bearing faces at the calculated seating height instead of unsupported
caps. Preserve connector and screw clearance. The build checks that downward
surfaces above the print bed are at least 45° and that the clips still retain
the PCB when lifted. This checks geometry, not retention force or print quality.

The optional logo inlay is `router-heltec/src/logo_inlay.scad`. It reads the
shared profile and dimensions from its matching lid. The current Heltec tree is
80 mm wide at [53,47.5], with a 0.8 mm recess leaving 1.6 mm of lid beneath it.
The inlay stands 0.4 mm proud (1.2 mm total thickness). Preserve a 3 mm margin
from lid edges, the display opening and screw holes. The old 40 mm lid/inlay
are not compatible; this enlargement is Heltec-only.
Both parts use `router-heltec/src/mariko_logo_vector.scad`, generated by
`scripts/import_logo.py` from the original `tree` path in the user-supplied
root-level `mariko-sticker.svg`. Preserve the original cubic curves: no bitmap
tracing or curve refitting. Sampling error is at most 0.005 mm at 80 mm width.
The generator also projects grip centres onto the outline and exports a
tree-only SVG plus source hash/provenance. Keep the supplied sticker, shared
branding assets and other variants unchanged. Rebuild the lid and inlay
together after changing this profile.
The full build also runs `scripts/build_inlay.py`; use that focused script for
inlay-only fit tuning. Both inlay and cropped root fit piece must be single,
watertight solids with thickness equal to recess depth plus proud height. The default is 0.05 mm
edge clearance with six local 0.04 mm interference spots above a 0.2 mm lead-in.
Grip patches must stop at the lid surface; use 0.2 mm print layers.
Check each grip spot and exclude any other lid interference. Geometric contact
does not validate friction/holding force; the user permits a tiny glue spot if
needed. Print-fit and handling of the thin tree remain physical checks.

The optional plain lid is `router-heltec/src/plain_lid.scad`, using the shared
design's existing `lid_logo=false` switch. Keep its screen opening, screw holes
and underside USB-C relief identical. The full build also runs
`scripts/build_plain_lid.py`, checking its watertight mesh and matching overall
dimensions, and exports `stl/router-heltec-lid-plain.stl` separately.

### DFR1195 conversion for the Heltec router case

The user chose a DFR1195 holder plus a **lid without a display opening**, after
reporting about **40 mm from the connected board edge to the USB-C cable bend**.
They then requested a **clip-in screen blank** as an alternative that reuses
the existing lid. Deliver both lid options, with the blank as the smaller print.
Do not restore the earlier screen-alignment proposal. Preserve the existing
Heltec base, lids, port covers, logo inlay and original `router/` variant.
`router-heltec/src/dfr1195_adapter.scad` rotates the DFR1195 90 degrees, putting
its PCB at X=40..85, Y=65..138, underside Z=20.4. USB-C faces the right cable bay.
It uses the existing cradle bosses [71.155,86.5] and [71.155,122.9], with four
corner posts on the manufacturer's 66 x 38 mm pattern. Holder print size is
46 x 74 x 15 mm, with a 3 mm frame, 8 mm rails, 6 mm post seats and 2.1 mm pilots
7 mm deep. Six M2.5 x 6 mm screws are used: two case and four PCB fasteners.
Remove the Heltec/GPS holders; their integral base bosses remain untouched.
The inherited 8.5 mm header envelope leaves 1.5 mm lid clearance. USB routing
reserves the measured 40 mm straight run before an 8 mm centreline-radius bend;
the assumed split into 20 mm plug + 20 mm wire, 12 x 8 mm plug cross-section,
4 mm wire and 3 mm underside tails still need physical checks.
The matching `src/no_window_lid.scad` calls the shared `lid(window=false)`;
it retains the tree recess, inlay fit, screw holes and shallow underside relief.
It is NOT the existing logo-free `plain_lid.scad`, which retains a screen hole.
Run `scripts/build_dfr1195_adapter.py` for focused changes; the full build calls
it too. It exports `router-heltec-dfr1195-holder.stl` and
`router-heltec-lid-no-window.stl`, after checking meshes, actual screw-hole
geometry, bearing heights, board/case/cable collisions, driver access and the
filled window. Physical fit/thermal performance remain unverified.

`src/screen_blank.scad` reuses `service_cover()` for the existing 33.6 x 19.2 mm
lid opening, preserving reinforced roots, four preloaded fingers and two hooked
side fingers. Print size is 36 x 21.6 x 6 mm, outside face down, clips upward,
in PETG. Installed face is 1.2 mm proud, with 4.8 mm inward depth from lid top.
Use `scripts/build_screen_blank.py` to validate/export
`router-heltec-screen-blank.stl`: check four separate spring contacts, each hook
beyond preload at 0.6 mm pull, full coverage, no other lid interference and
clearance to the DFR1195 assembly. The full build includes this too. Remove it
by releasing the hooked fingers from inside with the lid off; print-fit and
holding force remain unverified. The window-cover interface reads live lid
dimensions and requires the lid thickness to match the side-cover wall profile.

The DFR1195 has no external Wi-Fi antenna connection. The user also requests
`router-heltec-wifi-antenna-blank.stl` for the unused left rear opening, which
printed slightly oval. `src/antenna_blank.scad` uses a 12 mm solid cap, 1.6 mm
thick, a 6 mm stem with 4 mm internal bore and four 1.2 mm slots, a 6.8 mm
retaining lip behind the 4 mm panel and a 4.8 mm tapered tip. Overall height is
7.6 mm. Print PETG face-down/fingers-up; release from inside for removal.
`scripts/build_antenna_blank.py` checks the mesh, print slopes, four hook
contacts, nominal 6.5 mm bore clearance and 7 x 5.8 mm oval proxies in both
orientations with 0.15 mm inward quadrant shifts. Actual oval dimensions,
spring force and strain are not measured; do not describe this as qualified
elastic simulation or a weatherproof seal. The full build includes this export.

### MarikoNode sensor case

`sensor/src/sensor_box.scad` uses the B16 board centre as XY origin with
the antenna at +Y. Preserve the 75 × 97 mm seat pattern and the open waist
for the 61.5 mm holder. The bare SEN0676 drops into four corner guides and
two spring catches above a DFRobot-section-derived integral lens with a flat inner face and a recessed convex outer face. The tip and flat base share Z = 0. Keep the 22.4 mm board gap and the open flare below the lens. No second window. Keep the floor continuous
and retain the same socket and lens in the test sample. The vertical bridge
bracket engages the long side only. The default plate carries four M10 × 40 bolts with 16 mm hex heads
and closed-ended tracks. Preserve the −Y M8 service opening on every base, the +Y antenna seats,
their outside hex pockets, the connector test piece, the LoRa-only shell option, the recessed
80 mm Mariko tree shared with the Heltec router lid and antenna clearance
with all three spacer pairs (15°, 25°, 35°). Keep the open-ended rail base for the earlier
brackets. Preserve the independent keeper and lock, vertical release and
long-edge solar tilt away from the bridge. Keep the four dedicated M3 × 10 midpoint clamps
and four M3 × 16 solar pilots outside the continuous tube groove. Preserve the 6 mm wraparound skirt and
3 mm inner lip. Reuse the optional Heltec router insert STL and root trial directly.
The two gasket meshes represent purchased tubing. Rebuild with
`python3 sensor/scripts/build.py` after geometry changes. See `sensor/README.md`
for the physical checks and unverified interfaces.

### Compact radar battery holders

**Two protected cells, two parts (current):** dropped with cells in, the
one-piece end-arm holder's bar tore off its arms (user: "bar off the arms"),
and sticky tape was very hard to thread through its 0.6 mm notches. The user
proposed two parts: bottom clips plus a separate upper contact part.
`battery-holder/src/two_part_cradle.scad` and `scripts/build_two_part_cradle.py
[--cells 2|3]` produce `stl/battery-{2,3}-protected-two-part-{base,frame}.stl`:
a clip base (thermistor post, snap lugs at X=27..33 on both edges) and a
contact frame printed upside down without supports (end bars, edge rails,
roof), 71.8 mm long, top 20.7 mm. Edge rails become legs between the clip
sections bearing on the clip ends, with windows that snap onto
the lugs; beyond the foot nothing is below 9.6 mm. User tape is 5–6 mm: band
10.2..16.2 mm, 1.5 mm open slot to 16.5 mm in the left rail, right rail solid.
Keep length 71.8 mm (tight fit). The print part must be a rotation
(`rotate([180,0,0])`), never `mirror`: the first print was mirrored, which put
the slots on the right once installed; the build checks this. The user found
the first frame too flimsy for good contact: a roof fills the space above the
cell shoulders from the rail level to the top, full length, with arcs 0.4 mm
outside each cell.

The user then requested a three-cell version, **at most 60 mm wide** (65.5 mm
was too wide). The 60 mm print **bowed at the bottom** with the cells in; about
2 mm of width was spare. Both cell counts now use the **slim** design (the
user asked for the two-cell version to match): one cradle block per clip
section, drawn for **18.5 mm cells** (`fit_d`; cells rest on the deck, axis
12.45 mm), 1.5 mm between lanes and at each edge (two cells 41.5 mm, three
61.5 mm). Do not go back to 18 mm lanes in one rigid block: the excess
diameter adds up across the row. Outer walls 1.45 mm with 25° lips; dividers
with small 15° lips on both faces (user: shape them to hold the cells, "not
too much or you won't be able to get them in"; 0.27 mm over an 18.5 mm cell,
about none over 18 mm; `divider_lip_angle`). A divider cannot bend towards a
fitted neighbour, so keep divider lips well below the outer lips; fit the
middle cell first. No centre rails. The build checks base retention of every
cell and that the roof holds every cell lifted 0.8 mm. The bead drops into the
notch between the bottoms of cells 0 and 1 (centre 7.19 mm up, ~0.05 mm from
18.5 mm cells; `thermistor_gap`). Its leads run down a 1.5 mm slot on the
post's −Y side into an open 1.5 × 1.5 mm deck groove. The user found the
first groove (X=30) ran under the snap lug, so leads had to be threaded and
soldered in place, "which is not ideal". It now jogs along the post's −Y face
to X=25.5 (`wire_exit_x`, between clip end and lug) and out to the −Y edge;
nothing may cover it from above (the build probes this). `slim=false` /
`--shells` still builds the earlier 60 × 43.4 mm separate-shell two-cell design
(exports `*-shells-*.stl`; do not commit them), which must stay geometrically
identical to its last committed STLs. Build the frame from exact polyhedra
(`box`, `prism_y`): mixing quantised 2D extrusions with cubes left slivers.
The user printed the 61.5 mm three-cell holder with the open groove and
reports it good (2026-12-12, fit reference `b4f3984`). The next slim revision
adds recessed −/+ marks in each lane and two stops on the +Y edge. Its shorter
+Y leg (X=25.6..34.4) fits between the stops. The −Y leg (X=24.2..35.8)
strikes both stops during reversed straight-down insertion before the tape
reaches the cells. Print the keyed base and frame as a pair. The builder
checks each hook independently and measures roof retention away from the end
bars. For custom slim sizes, pass `--fit-d` in millimetres. The deck outline
uses the same 2D grid as the clip profile to avoid slivers at decimal widths.
The keyed fit, drop strength, snap force and tape fit need physical checks.

**Two protected cells, taped end bars on arms (one piece, superseded):** the terminals would not take
solder, so the user wants end walls back for two 69 mm protected 18650s, but
not coming up from the board: the cells overhang the allotted space and fit only
above the electronics there. Keep the 60 × 43.4 mm foot. The user proposed
either arms from the clips along front and back or a clip over the top, with
copper tape and negative-side dimples; side arms were chosen because they add
no height. `battery-holder/src/end_arm_cradle.scad` and
`scripts/build_end_arm_cradle.py` produce
`stl/battery-2-protected-end-arm-tray.stl`, 71.8 × 43.4 × 18.2 mm. Only the foot
touches the board; nothing sits under the cells, and nothing exceeds the width
or cell-top height. The user found the 45° arm undersides fouled components
beyond the foot: arms and bars are now flat underneath at 9.6 mm (the old
negative-bar bottom) and nothing beyond the foot goes lower. This needs print
supports from the build plate; do not restore sloped arms. Front/back/centre arms carry 1 mm round-topped bars;
1 mm dimples at the minus end; 0.4 mm nominal taped preload. The user's tape is
narrow: one strip per end across both terminal centres, through open-bottomed
0.6 mm notches in the centre and left arms, exiting the left side (+Y with the
minus end down) for soldering. The right arm stays solid. The thermistor (user: bead
about 4 mm) moved to the middle: no side groove; a 2 × 5 mm post at X=30
between the clip sections holds it in a 90° cone, centred at axis height
between the cells (4.1 mm apart, ~0.05 mm nominal gap each side). Tape, force,
fit and thermistor contact remain physical checks.

**Open-ended two-cell holder:** the user reports the ended two-cell holder will
not fit as it is, and requests the raised platform and holding clips with no
ends; they will solder the cells in. This supersedes the earlier one-cell-only
scope for this variant alone. `battery-holder/src/open_end_snap_cradle.scad`
and `scripts/build_open_end_cradle.py` produce `stl/battery-2-open-end-tray.stl`,
60 × 43.4 × 16.6 mm. The user rejected the first 71.8 mm version: it is now just
a clip, so it must be no longer than the batteries, may be shorter, but not too
short. 60 mm is below the 64 mm short cell and the 69 mm protected cell. The
raised platform runs the full length (flat foot, no overhang, no supports),
keeping the wired holder's 3.2 mm platform-plus-floor height. It keeps 24 mm
clips reaching both ends (X=0..24, 36..60), 25-degree lips and the −Y thermistor
groove at midlength (under the first lane only), at 22.1 mm lane pitch. Do not
add end walls, bumps, holes or marks. The exact length, groove side and whether
the groove is wanted are unconfirmed. Nothing restrains the cells axially;
do not claim otherwise. Keep every other holder and STL unchanged.

**Wired-contact alternative:** copper tape proved fragile, so the user requests
holes and solder-head seats instead. Keep the copper-tape holder unchanged.
`battery-holder/src/wired_snap_cradle.scad` and `scripts/build_wired_cradle.py`
produce `stl/battery-1-protected-wired-tray.stl`. Insulated wire is about 1 mm;
bare conductor sits in the wall, with 1.2 mm holes so the insulated wire body
can pass through while threading a pre-formed, cooled head from the inside.
The initial 0.8 mm idea was rejected because it would obstruct that assembly.
Both inside faces have 3 mm solder pockets. Retain the negative-side 5 mm-wide,
1 mm-high bump and recess its pocket 0.5 mm from the original apex, leaving
1.5 mm backing around the through-hole. The positive pocket is 0.5 mm deep in
the flat 1 mm wall. Both holes/pockets stay on the battery axis at Y=10.65,
Z=12.2 mm above the printed mounting underside. Raised +/- marks now sit 5.5 mm BELOW
each hole; do not centre the bores vertically on the shorter end flaps.
Illustrative 2.8 mm solder heads peak 1.0 mm beyond the negative flat wall
(level with the original bump apex) and 0.2 mm beyond the positive flat wall.
These targets preserve 68.6 mm contact gap and 0.4 mm total preload. The cell
starts at X=1.8 in the relaxed preview; only the solder heads should preload it.
Actual solder/contact performance is unverified. The build probes the retained
bump, both pocket floors, hole/pocket centring in both axes and both head peaks.
Keep 67 mm footprint, 71.8 mm body, 72.8 mm marked envelope, 25-degree lips and
1.4 mm step. The step was lowered by 0.6 mm, rather than the initial suggested
1 mm reduction, to leave a 1.2 mm floor below a new 2 mm-deep thermistor groove.
The battery-facing groove is 3.6 mm wide along X (widened from 3 mm, which the
user found always a little tight; same in the open-ended holder), at X=33.5 (base
midlength), opening from the **−Y / Y=0 edge** to Y=10.65: length 10.65 mm,
half the width. The user corrected the original +Y opening to this opposite side.
Mirror only the slot, not the holder, end contacts or polarity marks.
It stays between the retaining sections and preserves the flat mounting underside.
The user reports 0.5 mm mounting tape: installed printed height is 17.1 mm and
cell top 21.7 mm above the board before tape compression. Printed height is
16.6002 mm, cell top 21.2 mm above its underside. The 1.2 mm groove floor is a
design margin, not a physical strength qualification; sensor fit/contact need a
trial. Build checks include the groove dimensions, floor and clear side entry.
Export only plastic. Wire/solder geometry is for previews/probes.
Build checks include both through-holes, pocket depth/diameter, backing, marks,
head-to-plastic and wire-to-plastic clearance, target preload, relieved cell
clearance, lip capture and overhang clearance. Check fit of the actual bare
wire and formed heads. Solder wire ends away from plastic and cells, install
cold, and preserve the existing protected-cell variant as the comparison.

The user has now confirmed that the reinforced curved holder works for the
shorter unprotected cells. Preserve that working geometry and its exports; the
next task is a separate longer protected-cell version with the same retention.

**Latest scope: one longer protected cell only.** The user confirms that raising
batteries above the thermistor would prevent lid closure, ruling out the raised
two-cell layout. Three cells also cannot fit. The protected battery is **69 mm
including its cap**; diameter remains assumed 18 mm. The latest mounting base is
**67 mm** (shortened from 68 mm after a tight physical fit between components),
flush with one end of the upper cradle, with the entire overhang at
the other end. Retain only a shallow step for that overhang, not a lift above
the thermistor. The reported 70 mm plug-to-pin distance is along the board, not
connector height; the user subsequently estimated 69 mm available for the body.
The full upper tray still needs extra space beyond the mounting footprint.
Do not alter the working short-cell exports or develop another protected two-
or three-cell holder unless the user changes the installation constraints.
Latest retention proposal: curve the holder's upper sides inward for a press-in
snap cradle, replacing the separate bars. The latest concept uses two independent
24 mm-long retaining sections per cell, smooth entry/contact edges and top removal with
the base still fixed. `../archive/battery-holder/snap-cradle.scad` is a visual
retention study using the old 18 mm diameter only; it is not a protected-cell
fit or strength qualification. Final lips need the new cell diameter and a
physical PETG test. The concept includes continuous 1 mm end walls for copper
tape, separated from the curved sides by 1.2 mm relief gaps. Its 66.8 mm length
is the old holder envelope, not a new-cell fit. Longer sections need a physical
removal-force trial. The separate protected-cell source now uses the confirmed
69 mm length; lift and cap contact fit remain to be verified.
`battery-holder/scripts/build_snap_cradle.py` exports the current concept as
`battery-{1,2}-snap-fit-test.stl`, checking connected, watertight meshes and
dimensions. These are short-cell fit tests (64.8 mm plastic gap, 18 mm diameter
placeholder), not protected-cell replacements. The curved shells are now
1.6 mm and the floor 1.8 mm following feedback about flimsiness. Centre the
inner and outer arcs on cell_z so floor/shell changes preserve radial clearance.
Outside dimensions are 66.8 × 21.3/43.4 × 14.8 mm; cell tops are at 19.8 mm.
The exporter also checks seated clearance and retention at 0.8 mm lift; physical
force/fatigue remain unverified. Keep these fit-test files distinct from the
historical bar-retained trays and from the eventual longer-cell revision.
The separate `battery-holder/src/protected_snap_cradle.scad` uses a 67 mm
mounting plinth and a 71.8 mm upper tray (4.8 mm overhang at +X, flush at X=0).
The flat wall spacing is 69.8 mm. A 5 mm-wide, **1 mm-high** rounded bump
backs the negative copper contact at the flush end. The nominal plastic/taped
gaps at its centre are **68.8/68.6 mm**. The user explicitly wants the 69 mm cell
to push the ends outward for tape contact: 0.4 mm total nominal preload, shared
as 0.2 mm per end in a geometric clearance proxy. Keep the walls continuous.
The build permits relaxed interference only within narrow terminal masks;
all other interference is rejected. It also checks clearance after translating
each end outward by half the nominal preload. This proxy does not simulate
wall bending, holding force or fatigue. Curved-lip retention must pass after
excluding axial contact masks, so end pressure cannot masquerade as retention.

The protected holder's curved lips now wrap 25° above the equator rather than
20°, adding approximately 0.8 mm of inner arc per side. Keep 1.6 mm shells and
rounded tips. The build checks the actual opening at the section end and the
rounded lip height (16.5925 mm opening, 17.2002 mm printed height at defaults).
The lips rise slightly above the end walls but remain below
the installed cell top. Increased insertion/removal force and vibration
retention require physical checks; do not claim a shake test from geometry.

Raised outside polarity marks are 0.5 mm proud, 5 mm wide with 0.8 mm strokes:
minus at the flush/bumped end, plus at the overhanging end. They embed 0.1 mm into
the flaps. Body length remains 71.8 mm; relaxed overall length including marks
is **72.8 mm**, and the footprint remains 67 mm. End-wall flex further increases
installed length; physical fit is pending. `scripts/build_protected_cradle.py`
exports a 72.8 × 21.3 × 17.2 mm STL including the marks, using the existing 2 mm
step, and checks the exported bump and plus/minus geometry. Cell-top height
is 21.8 mm. Print supports are needed under the 4.8 mm cantilever; marking
print quality also needs inspection. Do not overwrite working short-cell STLs.
The user also suggests a diagonal single-cell layout. Compare it with the raised
layout using the complete holder and bar-service envelopes. Do not assume the
66 × 54 mm reservation's diagonal guarantees fit: simple rectangular screening
already rejects 69 × 18 mm bare cells and the current 66.8 × 21.9 mm tray within
that strict rectangle. Actual cell size and usable space outside the reservation
remain unknown; a narrower/reshaped holder or overhang may still be needed.

The following describes the existing short-cell files:

`battery-holder/` contains one-, two- and three-cell variants for user-measured
64 mm-long, 18 mm-diameter cells, side by side and wired in parallel by the user.
**The user revised the outside length limit to 67 mm** after the 65.8 mm first
print was about 1 mm tight and the end walls splayed. The revised model is
66.8 mm long, adding exactly 1 mm between the contacts. Keep the original
reported 64 mm cell length separate from `length_fit_allowance=1.0`: the 65 mm
fit envelope is an empirical print correction, not a new battery measurement.
The relaxed plastic/taped gaps are now 64.8/64.6 mm. The user needs to replace
batteries while the tray stays fixed to the board. The user rejected long
flexible U clips and chose taller walls with slide-through bars. Each bar now
has a forked snap catch at the far end: squeeze both prongs and withdraw sideways.
The rigid bar underside MUST be at the nominal cell top (19 mm), with no intended
gap or wrapper preload. Bars are 2 mm thick; slot roofs make the tray 22.2 mm high.
Do not restore slide-on rings, U clips or underside grooves. Reprint tray and bars
together. Outside ribs support the tall rails; do not thicken the inside walls
above the cells, since that blocks vertical battery removal.
Keep 0.8 mm continuous end walls and provisional 0.1 mm copper tape at
each terminal. Tape thickness, chemistry and actual terminal geometry remain
unconfirmed. Do not substitute nominal 18650 dimensions for the measurements,
exceed the revised 67 mm limit, or claim electrical/charger compatibility.
Run `python3 battery-holder/scripts/build.py` after geometry changes. Keep all
tray and bar exports and the one-cell fit piece single connected, watertight
solids. Both ends must offer uninterrupted tape backing across all cells, as
requested by the user. Longitudinal rails stop 0.8 mm short of the relaxed
contact lands, allowing the walls to flex from the floor; keep these gaps clear.
Check tape-land continuity, relief gaps, cell/bar clearance, intended relaxed-wall
interference, each far-end hook, the head stop and every cell's contact/retention.
Verify exported bar underside height, retention with full upward slot clearance,
flat floor/rib feet and bar/cell removal sweeps above a fixed board.
Released forks use a geometric proxy with 0.9 mm inward free-tip movement each;
actual release force, side/tool access and fatigue require physical checks. The
shared end wall couples all contacts; full-width
contact pressure must be tested with every actual cell. Printed wall force,
creep, tape performance and physical fit remain
unverified. Assembly widths with bars are 24.9/44/63.1 mm and height is 22.2 mm,
excluding mounting adhesive and service access. Side withdrawal travel is about
23.4/42.5/61.6 mm, plus grip access. The three-cell assembly exceeds the
PCB's recorded 54 mm battery reservation and is confirmed not to fit the box.
Use the user's XRDP display for previews when available; see its render script.

## Adding a New Device

When adding a new device case:

1. Create a new directory under the repo root (e.g., `new-device/`)
2. Follow the same structure as `xiao/`:
   ```
   new-device/
   ├── src/          # Source SCAD files
   ├── test/         # Test and preview scenes
   ├── stl/          # STL exports
   ├── scripts/      # Any verification tools
   ├── images/       # Renders
   └── README.md     # Device documentation
   ```
3. Update the main README.md to include the new device
4. Add device-specific invariants to this CLAUDE.md if needed

## Branding Assets

The `branding/` directory contains shared assets used across all devices:

- `branding/logos/` - Logo source files (SCAD traces, SVGs)
- `branding/images/` - Reference images, comparisons, and examples

### Branding Elements

All Mariko Earthgrids devices carry the Reality2 hallmark and may include:

- **Mariko tree mark** - Auto-traced from the official logo, mirrored to read correctly after installation flip
- **Reality2 hexagon** - Pointy-top ring with hub-and-five-spokes node network (top vertex direction empty)
- **Braided river waves** - Decorative element flowing along device features

Branding is debossed ~0.4mm into visible faces (prints as crisp first-layer engraving). Feature sizes are kept above ~0.45mm for 0.4mm nozzle compatibility.

### Logo Tracing

When tracing logos for new devices:
- Use high-resolution source images
- Maintain feature sizes above 0.45mm for printability
- Consider the installation flip when placing asymmetric elements
- Test print before committing to production
