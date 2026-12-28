# Compact Radar Sensor Box battery holders

## Commercial holder · 5 mm spacer trial

[Spacer STL and H2S, A1 and A1 mini projects](../../../sensor/battery-spacer/)
for the reported 75 × 40 × 20 mm commercial holder. The plain block is
60 × 34 × 5 mm, with rounded corners and solid material for drilling blind
screw pilots at the actual holder's fixing positions. **The 7 mm spacer
proved too high; the requested 5 mm version is the next fit trial.** Limit
pilot depth to 3 mm to retain 2 mm of plastic underneath. Avoid the radar
screw fittings and recheck lower-component clearance. A 20 mm loaded holder,
5 mm spacer and 0.5 mm tape total 25.5 mm, leaving 2 mm beneath the modelled
lid. Physical fit of this shorter version remains untested.

## Solid legs and recessed catches

**Reprint the base and the top together.** The new top has no rectangular holes in the legs. Each solid leg has a small inward-facing toe that engages a recess in the base. The old windowed top and old base are incompatible with this pair.

- [Two cells for B12/B14, H2S](../sensor/print/h2s/plates/B14-two-cell-holder.3mf)
- [Three cells for B16, H2S](../sensor/print/h2s/plates/B16-three-cell-holder.3mf)
- In the [full printer projects](../../../sensor/), use plate **1** or **2** on H2S and A1, or **5** or **6** on A1 mini.

![Old and new legs viewed from below. Blue is the frame, gold is the base. The lower row cuts through the retaining faces.](images/solid-leg.png)

Print the top upside down as supplied. Check the flat face of each toe for sag and both recesses for strands. Try the empty holder first. Align the signs and press down evenly above the legs. Check that both toes engage and resist a gentle lift. To release, ease both rounded ridges outwards just enough to clear the recesses, then lift the frame straight up. Avoid levering against the board. Check the copper and wires again with dummy cells before fitting batteries.

## B12 and B14 · two-cell base with USB plug pocket

[3D fit study with the top lifted](images/USB-holder.html#top-off) · [H2S project](../sensor/keyed/upgrades/B12-B14-USB-holder-H2S.3mf) · [Replacement base STL](stl/battery-2-protected-two-part-usb-base.stl)

The [B14 case plate on H2S or A1 and B14 holder plate on A1 mini](../../../) include this base and the standard top. For a [complete H2S holder reprint](../sensor/print/h2s/plates/B14-two-cell-holder.3mf), allow about 1 h 28 min and 19.0 g of ASA including the two gasket joiners.

Pair this base with the [standard two-cell contact frame](stl/battery-2-protected-two-part-frame.stl). The USB plug and wires stay on the base when the frame lifts off for battery changes. The earlier trial with a pocket on the top is incompatible with this base. The three-cell base uses the same catch design without a USB pocket.

With the cell positives pointing up, the pocket sits on the right, above the frame catch. The plug's 10 mm side lies parallel to the battery, the 4.5 mm side points out and the 6 mm depth runs along the cell. The pocket joins the full 3.2 mm deck across 7.2 mm. A 1.15 mm gap above the deck lets the outer battery wall flex. The nominal grip interference is 0.25 mm.

For a fit check or a replacement base, open the separate [H2S project](../sensor/keyed/upgrades/B12-B14-USB-holder-H2S.3mf).

1. Print **plate 1** to test the plug in the small pocket first (1.0 g ASA, estimated 29 min including setup). Check the wire exit and any raised moulding features.
2. Print **plate 2** for the complete replacement base (9.7 g, estimated 50 min). Print flat with the pocket opening upwards. Both plates were sliced without supports.
3. Ease the outer arm away and seat the housing with the wires passing the narrow end stop towards the negative ends. Route them clear of the frame catch. Check the lip has returned and test cell and top removal before mounting permanently. The pocket provides no electrical connection or strain relief.

The study uses the B12 and B14 layout with holder centre at KiCad (36.8, 95.2) mm. The wire colours in the model are illustrative. See the [board-specific USB notes](../sensor/b14-inserts.md#b14-wiring) before making a harness. Check the actual connector and wire bends on the bench.

Set `usb_clip=true` in [OpenSCAD](src/two_part_cradle.scad) with two cells. Use `part="base"` or `part="usb-sample"`. To regenerate, run `scripts/usb_ph4.py` with the sensor CAD environment, then `scripts/usb_view.py` with esbuild on PATH and NODE_PATH pointing to the sensor preview dependencies.

## Two protected 18650s, two parts: clip base and taped contact frame

The one-piece end-arm holder below worked, but dropped with the cells in, an end
bar tore off its arms, and threading sticky copper tape through its 0.6 mm
notches was very difficult. As the user suggested, it is now two parts.

- [USB pocket base](stl/battery-2-protected-two-part-usb-base.stl) · [Plain base](stl/battery-2-protected-two-part-base.stl) ·
  [contact frame](stl/battery-2-protected-two-part-frame.stl) ·
  [parametric source](src/two_part_cradle.scad)
- **Keyed base and frame, two or three cells.** Print both parts from the same
  revision. Two stops on the tape-exit edge of the base fit around the shorter
  frame leg. Lowered straight down backwards, the long leg hits both stops
  while the copper tape is still above the cells. The keyed pair has been
  checked in CAD and awaits a physical fit test.
- **Both sizes** keep the 2 mm end bars and four open copper slots. The spring legs grow from 1.2 to 1.5 mm thick and widen into a curved root at the roof. Each toe is 2.15 mm thick at its widest and overlaps the base by 0.60 mm in a 0.85 mm deep recess. Short ribs support both ends of the retaining face as it prints. The 0.7 mm release ridges sit above the nearby board components. The contact planes, cell spacing and board footprint stay in place.
- **Two-cell dimensions.**
  The base measures 60 × 50.4 × 17.0 mm including the pocket, or 60 × 41.5 × 17.0 mm without it. The frame measures 73.8 × 42.9 mm across the ridges with its top at 20.7 mm.
  - One cradle block per clip section, drawn for 18.5 mm cells (`fit_d`).
    The outer walls have 25° lips and the divider has small 15° lips on both
    faces. See the three-cell section below for why.
  - No centre rail: the roof joins the bars, and the contact strip passes through
    slots in both side rails.
  - The thermistor bead sits in the notch between the bottoms of the two
    cells, 7.2 mm above the board, on a shorter post.
  - **Thermistor wires:** open from above all the way, so a ready-wired
    thermistor can be pressed in; no threading or soldering in place. The
    leads go down a 1.5 mm slot on the post's −Y side, then along an open
    1.5 × 1.5 mm groove in the floor. The groove jogs beside the snap lug
    (between the lug and the clip section), not under it, and runs out to the
    −Y edge. Fit the thermistor before the cells.
  - The earlier separate-shell design (60 × 43.4 mm, user-printed, unkeyed) still
    builds with `slim=false`, or `build_two_part_cradle.py --shells` (written
    to `*-shells-*.stl`); its STLs are in git history before this revision.
- **Second revision, after the first print:**
  - The first frame STL was *mirrored* rather than turned over, so once
    installed its tape slots were on the right. The print part is now a
    rotation, and the build checks both slots and the keyed leg orientation.
  - The user found the first frame too flimsy to hold a good contact. A
    **roof** now fills the space above the cell shoulders, from the rail level
    up to the frame top along the whole length. Its arcs stay 0.4 mm outside
    each cell.
- **Copper on the bench.** Both contact bars have a 2.1 mm slot on each
  side. Form one 5–6 mm wide strip across the inside face of each bar and
  fold both ends around the edges onto the outside face. Form the minus
  strip over the dimples. Leave the lead-in chamfer clear. The model uses
  0.1 mm copper. Check the actual strip thickness and bends with dummy
  cells before snapping the frame home. A thicker strip reduces the gap
  between contacts by twice the increase in thickness.
- **Fitting:** press the thermistor leads into the groove and the bead into
  its cup. Follow the recessed − and + in each lane when clipping in the cells.
  All positive terminals face the same end. Match the signs on the frame to the
  base, then press the frame straight down over the cell ends until both side legs click
  into the side recesses. Use the release ridges to disengage the toes.
- **Drop strength:** in an end-on knock, the side legs bear directly on the
  clip-section ends, so the base takes the load instead of a short joint at
  the foot edge. Each bar joins the rails over 4.2 mm of height above the tape
  slots on both sides and along the roof. The extra millimetre on each bar
  projects outwards. Check end clearance in any other enclosure. Drop
  strength still needs a physical test.
- The end bars still clear the mounting plane by 9.6 mm. The release ridges extend 0.7 mm past the sides. The minus end keeps its 1 mm dimples and the taped gap remains 68.6 mm (0.4 mm nominal preload).

Rebuild with `python3 battery-holder/scripts/build_two_part_cradle.py`. It
checks both meshes, footprint, frame-to-base clearance, the reversed frame
against both stops with the bars still above the cells, each snap hook catching
with the frame lifted 0.3 mm, the polarity marks, bars, dimples, roof, slots
(including their side in the turned-over print STL), legs,
the 9.6 mm limit beyond the foot, preload, clips, thermistor and lip retention.

These views show the B12/B14 two-cell holder with its fixed USB pocket and [solid legs](#solid-legs-and-recessed-catches). The plain base uses the same frame.

![Exploded: base, cells and contact frame](images/two-part-exploded.png)
![Assembled](images/two-part-assembly.png)
![Empty holder with frame fitted](images/two-part-empty.png)
![Frame with tape laid in, before fitting](images/two-part-frame-taped.png)

The base detail shows the stops, thermistor wire groove and polarity marks. The USB pocket stays with the base.

![Keyed base with polarity marks, both stops, and the open thermistor wire groove](images/two-part-base-wires.png)

### Three-cell version (61.5 mm base)

Three cells side by side. The user first set a **60 mm maximum width**; the
60 mm print bowed at the bottom once the cells were in, and about 2 mm of width
turned out to be spare. The lanes were 18.1 mm for 18 mm cells, but protected
cells are often fatter (the protection strip runs down the side). In one solid
block the excess adds up across three cells and spreads the outer walls. The
cradle is now drawn for **18.5 mm cells**, using 1.5 mm of the spare width.

**Print reference (2026-12-12).** The user successfully printed the 61.5 mm
revision with divider lips and an open wire groove at commit `b4f3984`. The
keyed revision uses its lane dimensions, thermistor route and contact spacing.

- [Base](stl/battery-3-protected-two-part-base.stl) ·
  [contact frame](stl/battery-3-protected-two-part-frame.stl) · same source,
  built with `cells=3`
- **Three-cell dimensions**. The base is 60 × 61.5 × 17.0 mm. The frame measures 73.8 × 62.9 mm across the release ridges with its top at 20.7 mm.
- Three 18.6 mm lanes leave 1.5 mm at each edge and between neighbours, so each cell
  no longer has its own shell:
  - **Outer walls:** 1.45 mm at the equator, with 25° lips over the two outer
    cells. These two cells snap in as before; each outer wall flexes alone.
  - **Dividers:** 1.45 mm at the equator, with small 15° lips on both faces
    (0.27 mm over an 18.5 mm cell, against 0.82 mm for the outer lips; over a
    true 18.0 mm cell they barely overlap, and the roof holds it instead). They are
    shaped to hold the cells, but kept small so the cells still go in: a
    divider cannot bend towards a fitted neighbour, so a cell going in pushes
    the row sideways against the outer walls. Fit the **middle cell first**,
    while the dividers can still bend into the empty outer lanes.
    `divider_lip_angle` sets the size (0 restores straight dividers).
  - **All three cells now clip in.** The frame's roof, 0.4 mm above every
    cell's shoulders, also holds all three down.
- **Frame:** no centre rails, which would be under 1 mm thick. The roof joins
  the bars, and the tape runs flat across all three terminals, through both
  side slots.
- **Thermistor:** the gap between cells is too narrow for the 4 mm bead at
  mid-height. The bead drops into the notch between the bottoms of the two
  −Y cells, at midlength. Its centre is 7.2 mm above the board, on a shorter
  post with the same 90° cup, about 0.05 mm from 18.5 mm cells. Set
  `thermistor_gap=1` for the other pair.
- **Thermistor wires:** as in the two-cell version: a slot down the post's
  −Y side, then an open 1.5 × 1.5 mm floor groove that jogs beside the snap
  lug and runs out to the −Y edge, under the right-hand cell and the frame's
  right leg. The user found the first groove passed *under* the lug, so the
  leads had to be threaded through and soldered in place; now nothing covers
  it. Press the leads in and the bead into its cup before clipping in the
  cells, which drop past the bead. The floor under the groove is 1.7 mm.
- The two outer legs engage the recessed catches in the base.
- **Measured cells:** `fit_d` in the source (18.5 mm) sets the lanes, lips,
  roof and bead together. If you measure your cells, set it to the largest
  diameter (across the protection strip) plus about 0.2 mm for the print.
  For example, append `--fit-d 18.6` to the build command to produce
  `*-18.6mm-base.stl` and `*-18.6mm-frame.stl` alongside the default pair.

Rebuild with `python3 battery-holder/scripts/build_two_part_cradle.py --cells 3`.
It runs the same checks as the two-cell version, plus the outer and
divider lips. It checks roof engagement above a clip section for each cell
lifted 0.8 mm, clear of both end bars, and checks that the base clips every cell.
Run `python3 battery-holder/test/test_two_part_diameters.py` for complete
three-cell regression builds at 18.2 and 18.6 mm.

The [solid legs](#solid-legs-and-recessed-catches) engage both sides of the three-cell base.

![Three cells, exploded](images/three-cell-two-part-exploded.png)
![Three cells, assembled](images/three-cell-two-part-assembly.png)
![Section through a clip: outer lips, small divider lips, roof](images/three-cell-two-part-section-clip.png)
![Section at midlength: bead in its cup, wire slot and groove to the −Y edge](images/three-cell-two-part-section-bead.png)

## Two protected 18650s with copper-tape ends on side arms (one piece, earlier)

The cell terminals would not take solder, so end contacts return for the
**69 mm protected cells**. The cells overhang the allotted space but fit above
the electronics there, so the end walls cannot come up from the board. Instead,
arms leave the clip ends beside the cells and carry a bar across each end.

- [Printable tray](stl/battery-2-protected-end-arm-tray.stl) ·
  [parametric source](src/end_arm_cradle.scad)
- The **60 × 43.4 mm foot and clips are unchanged** from the open-ended clip.
  Only the foot touches the board.
- Plastic envelope **71.8 × 43.4 × 18.2 mm**. Width is unchanged. The end bars
  top out at 18.2 mm, 3 mm below the cell tops (21.2 mm), so installed height
  is unchanged too.
- Front, back and centre arms run beside the cells, never under them. The
  earlier 45° sloping arm undersides fouled components beyond the foot, so the
  **arms and end bars are now flat underneath, 9.6 mm above the holder
  underside** (10.1 mm above the board with 0.5 mm tape). Beyond the foot,
  everything below that is clear, right up to the foot edge. Print with
  **supports touching the build plate only**, under the arms and bars.
- **Thermistor in the middle:** the side groove is gone. A 2 × 5 mm post
  between the clip sections holds the **4 mm bead** in a 90° cone, centred at
  the cell-axis height between the cells, where they are 4.1 mm apart: about
  0.05 mm from each cell nominally, so it touches both in practice. Fit the
  cells, then press the bead down between them onto the post. The leads can
  run along the valley between the cells, under the centre arms, to either end.
- Each end bar is 1 mm thick with a rounded top. Use **one narrow copper-tape
  strip per end, laid across both terminal centres** (12.2 mm above the
  underside); it also joins the cells in parallel. It passes through **0.6 mm
  notches between the bar and the centre and left arms**, then leaves the
  **left side** (+Y, viewed from above with the minus end down) where the wires
  are soldered, away from the cells. The notches are open underneath and reach
  2.5 mm above the terminal centre, so tape up to about 4.5 mm wide fits.
  Slide the tape up into them from below. The right arm stays solid.
- The **negative end (minus mark) has a 5 mm-wide, 1 mm-high dimple behind the
  tape for each cell**; the positive end is flat because the cap's button stands
  proud. Raised − and + marks are on top of the centre arms, clear of the tape.
- With 0.1 mm tape, the taped contact gap is 68.6 mm: **0.4 mm nominal preload**
  on the 69 mm cells, as on the single protected holder. The bars must flex to
  allow it; insertion and contact force are unverified.

Install the cells as before: press one end against its tape, then press the
cell down into the clips. Solder the wires to the tape before fitting the cells,
or quickly, to avoid softening the plastic. Tape durability, contact force and
fit in the box are physical checks still to do.

Rebuild with `python3 battery-holder/scripts/build_end_arm_cradle.py`. It
checks a single watertight mesh, that only the 60 mm foot touches the board,
nothing beneath the overhanging cells, nothing below 9.6 mm beyond the foot,
arm and bar positions, dimples, preload (relaxed overlap only at the terminals,
none after moving each end out by half the preload), clips, the thermistor post
and cone, bead clearance and lip retention.

![Two protected cells with taped end bars](images/end-arm-double-assembly.png)
![Empty holder showing arms, dimples and tape](images/end-arm-double-empty.png)
![Left side, where the tape leaves through the arm notches](images/end-arm-double-tape-exit.png)
![From below: flat arm and bar undersides beyond the foot](images/end-arm-double-underside.png)
![Section across the cells at the thermistor post](images/end-arm-double-thermistor-section.png)

## Open-ended two-cell holder — for soldered cells

The ended two-cell holder does not fit as it is, so this separate variant keeps
the curved clips and the wired holder's raised platform height, with
**no ends at all**. The cells are soldered to their wiring instead. It is now
just a clip, so it is **shorter than the batteries**. All earlier holders and
their STLs are unchanged.

- [Printable open-ended two-cell tray](stl/battery-2-open-end-tray.stl)
- [Parametric source](src/open_end_snap_cradle.scad)
- Plastic envelope **60 × 43.4 × 16.6 mm**: 4 mm shorter than the shortest
  reported cell (64 mm) and 9 mm shorter than the 69 mm protected cell, so the
  cells protrude at both ends.
- The raised platform runs the **full length**: a flat 60 × 43.4 mm foot with
  no overhang. Platform plus floor is 3.2 mm, so the cells sit at the same
  height as in the single wired holder.
- Two lanes at 22.1 mm pitch, each with two independent **24 mm-long** curved
  sections reaching both ends (X=0..24 and 36..60), 1.6 mm shells and 25° lips
  with a 16.59 mm throat. Adjacent lanes are separated by 0.8 mm. A 12 mm gap
  remains between the sections.
- No end walls, contact bumps, wire holes or polarity marks. **Nothing limits
  cell length**: cells can protrude past either end. Mark polarity yourself.
- The same **3.6 × 2 mm thermistor groove** as the wired holder (widened from
  3 mm, which was always a little tight): midway along the
  foot (X=30), from the −Y edge to the first cell's centreline (10.65 mm),
  leaving a 1.2 mm floor. Mirror the STL in the slicer to move it to the other
  edge; set `thermistor_slot=false` to omit it.
- Cell axis 12.2 mm and cell top 21.2 mm above the printed underside (18 mm
  cells). With 0.5 mm mounting tape: holder about 17.1 mm and cell top 21.7 mm
  above the board, before tape compression.

`upper_l` sets the overall length; the clips and groove follow it. Print
flat, clips up, in PETG. No supports are needed.

**Nothing restrains the cells along their length** except clip friction and
the wiring. The nominal radial clearance is 0.05 mm, so friction may be slight;
do not let solder joints carry the load. Solder with the cells out of the
holder, or keep heat away from the clips. Grip, removal force, fit in the box
and lid clearance are unverified.

Rebuild with `python3 battery-holder/scripts/build_open_end_cradle.py`. It
checks a single watertight mesh, a length below the shortest cell, the
full-length foot, that no plastic crosses either lane's bore from end to end,
each lane's clips and throat, the groove, seated clearance and lip retention
of each cell at 0.8 mm lift.

![Open-ended holder with two cells](images/open-end-double-assembly.png)
![Empty open-ended holder](images/open-end-double-empty.png)

## Wired-contact alternative — experimental

The copper tape was too fragile in the user's trial. This separate variant
replaces it with bare-wire feed-throughs and small solder-head pockets. The
[original copper-tape version](stl/battery-1-protected-snap-tray.stl) remains available.

- [Printable wired-contact tray](stl/battery-1-protected-wired-tray.stl)
- [Parametric source](src/wired_snap_cradle.scad)
- Each end has a **1.2 mm through-hole** and an inward-facing **3 mm-diameter
  solder pocket**. At the **negative end**, the pocket is recessed 0.5 mm into
  the nominal top of the retained **5 mm-wide, 1 mm-high bump**. Its floor has
  1.5 mm of backing around the wire hole. At the **positive end**, the pocket
  is 0.5 mm deep in the flat 1 mm wall, leaving 0.5 mm backing.
- The user's insulated wire is about **1 mm** across; only the stripped
  conductor sits in the hole when assembled. Its bare diameter remains unmeasured.
  The 1.2 mm bore lets the insulated body pass through while threading the wire
  from the inside, after forming the solder head away from the plastic. Check
  the actual printed clearance before assembling.
- Both holes and solder pockets lie on the **battery centreline**: 10.65 mm
  from either side and **12.2 mm above the printed mounting underside**. This is above
  the flap's midpoint because the battery extends above the flap.
- Polarity marks remain raised 0.5 mm and now sit **5.5 mm below the holes**:
  minus at the flush end, plus at the overhanging end. The wire goes through
  the central hole, not through either symbol.

The mounting base remains **67 mm long** and the body 71.8 mm long. The
pedestal step is now **1.4 mm**, reduced from 2 mm by 0.6 mm. This leaves 1.2 mm
of material under the new thermistor groove while lowering the battery. The 25°
curved lips and 1.6 mm shells are preserved. The plastic envelope including
marks is **72.8 × 21.3 × 16.6 mm**. External wire routing needs additional space.

The **3.6 mm-wide × 2 mm-deep thermistor groove** (widened from 3 mm, which the
user found always a little tight) opens towards the battery from
the **−Y (Y=0) side**, corrected to the opposite side after the user's review.
It runs **10.65 mm**, exactly half the holder's width,
to its width centreline. It lies midway along the 67 mm mounting base (X=33.5),
between the retaining sections. A **1.2 mm floor** remains beneath the groove;
the underside remains flat for mounting tape. The requested full 1 mm height
reduction would have left only 0.8 mm there. The 1.2 mm choice adds design margin,
not a tested strength guarantee. Verify the actual thermistor fit and contact
against the cell; the groove dimensions do not establish its temperature response.

With the user's **0.5 mm double-sided tape**, the printed holder reaches about
**17.1 mm above the board**, and the installed cell top **21.7 mm above the board**.
The hole axis is 12.7 mm above the board including tape. These are geometric
heights before tape compression; check the actual lid and component clearance.
Keep tape under the flat underside rather than filling the thermistor groove.
Only the plastic tray is included in the STL; the preview's silver contacts
and copper-coloured wires are illustrations, not printed parts.

The illustrated solder heads are **2.8 mm wide** to fit the 3 mm pockets.
At the negative end, aim for a solder peak **1.0 mm above the flat inner wall**,
level with the bump's original, unrecessed apex. This is 0.5 mm above the pocket
floor; the remaining curved rim around the recess is lower than that peak.
At the positive end, aim for **0.2 mm above the flat inner wall**, or 0.7 mm
above its pocket floor. These asymmetric targets preserve the **68.6 mm
contact-to-contact gap** and approximately **0.4 mm total end-wall spread**
with a 69 mm cell. Do not add the earlier 0.6 mm protrusion on top of the bump.
Actual solder shapes vary; measure the peaks and check the physical fit.

Form the soldered ends on the wires away from the printed holder, with the
battery removed. Feed the free wire ends from the pocket side out through the
holes and seat the cooled heads in the pockets. Secure the insulated wire
outside the flaps so a pull does not load the small contact seats. Do not solder
to the battery itself; see [Panasonic's battery safety guidance](https://www.panasonic.com/global/energy/study/academy/safety.html).
The printed pockets locate the contacts; contact resistance, current capacity,
wear, solder shape and end-wall durability have not been validated.

Print base down, cavity up, supporting the 4.8 mm overhang. Check and clear the
small horizontal holes after printing. Rebuild with
`python3 battery-holder/scripts/build_wired_cradle.py` from the `parts/current` directory;
set `OPENSCAD` for the executable or `--wire-hole` to tune the hole diameter.
The build checks watertightness, footprint, lip opening, both bore diameters,
pocket diameters/depths, the retained negative bump, horizontal and vertical alignment with the battery
axis, wall backing and polarity marks below the holes. It checks the
illustrative heads for pocket clearance and target preload, and requires cell
clearance when each contact end is translated outward by 0.2 mm. It also checks
the groove width, half-width length, depth, 1.2 mm floor and unobstructed side
entry against the exported mesh. This is a
geometry proxy, not a spring or electrical-performance test.

![Bare tray with feed-through holes and solder pockets](images/wired-single-empty.png)
![Illustrative soldered wire contacts fitted](images/wired-single-contacts.png)
![Section through both contact pockets](images/wired-single-section.png)
![Thermistor groove opening from the corrected side](images/wired-single-thermistor-slot.png)
![Cross-section through the thermistor groove and battery](images/wired-single-thermistor-section.png)
![End-on alignment: orange circle and cross show the battery outline and centre](images/wired-single-alignment.png)

The orange alignment guides are preview overlays only; they are not printed.

## Protected cells — 69 mm version

The user has confirmed **69 mm total battery length including the cap**. The
new [protected-cell source](src/protected_snap_cradle.scad) retains the working
curved grip, 1.6 mm shells, 1.8 mm cradle floor and continuous copper-tape ends.
The protected-cell revision is now **single-cell only**. The user reports that
raising two batteries above the thermistor would prevent the lid from closing.

The retaining curves now extend **25° above the battery equator**, up from 20°,
adding about 0.8 mm of inner arc at each lip. They retain the 1.6 mm wall
thickness and rounded tips. The measured mesh opening is **16.59 mm**, and the
printed height is **17.2 mm**. The narrower opening increases geometric capture;
actual insertion/removal force and resistance to shaking still need a print
trial. The taller lips remain below the top of the installed cell.

The upper tray body is **71.8 mm long**, with **69.8 mm between the flat end
walls**. A **5 mm-wide, 1 mm-high rounded bump** inside the flush end backs the
negative copper contact. The end wall stays continuous behind it. Press the
tape smoothly over the bump when applying it.

The bump leaves a **68.8 mm plastic gap**, or **68.6 mm** with the illustrative
0.1 mm tape at each end. For the user's 69 mm battery, this deliberately asks
the ends to spread **0.4 mm in total** (about 0.2 mm per end if shared equally).
The user explicitly requested this outward flex to improve tape contact.
This replaces the previous 0.5 mm bump and its loose-fit allowance. Actual
contact pressure, insertion force and long-term wall flex need a physical trial.
The preview cell is centred in the preloaded position; relaxed assembly views
therefore show intentional overlap at the end contacts.

Raised **− and + marks** sit on the outside end flaps, **0.5 mm proud**, using
5 mm-wide symbols with 0.8 mm strokes. The **−** is at the bumped, flush end;
the **+** is at the opposite end. These marks add 0.5 mm beyond each end of the
body, making the relaxed maximum length **72.8 mm including the marks**.
Leave the outside marks visible when routing the copper tape. End-wall movement
under preload adds to the installed length; the lid/box fit needs a physical check.

The mounting plinth remains **67 mm long**, flush with the body at X=0. The
upper body overhangs **4.8 mm at the opposite end** (+X), in addition to the
raised mark there. Aim this extension towards the available space. The mounting
base was shortened from 68 to 67 mm after the user found it tight between the
components; neither the bump nor the marks change that mounting footprint.

- [Single-cell protected tray STL](stl/battery-1-protected-snap-tray.stl):
  **72.8 × 21.3 × 17.2 mm** relaxed printed envelope including polarity marks,
  with a **67 × 21.3 mm** mounting face. Body length is 71.8 mm.
  The shallow step is **2 mm**; installed cell top is 21.8 mm above the mounting
  surface. The step is not intended to lift the battery above the thermistor.

**Diameter is still assumed to be 18 mm**, carried over from the working short
cells. The raised cap's detailed shape and electrical contact pressure are not
modeled. The 69 mm length is confirmed; diameter, closed-lid space and physical
fit still need checking. The single-cell layout does not overlap the thermistor
plug; its lift preserves the short mounting footprint under the longer tray.

Print base down with the cavity upwards. Provide slicer support under the
4.8 mm cantilever and keep it clear of the flexing lips and relief gaps. Remove
support before mounting. No separate retaining bars are required.

Rebuild with `python3 battery-holder/scripts/build_protected_cradle.py --cells 1`
from the `parts/current` directory (`OPENSCAD` selects the executable). Override
`--diameter` when measured; `--lift` adjusts the shallow step if a fit trial
requires it. The source and exporter accept only one protected cell. The build checks connected,
watertight meshes, dimensions, the mounting footprint and raised mark shapes.
Relaxed-cell interference must be confined to narrow contact masks at the two
terminal faces. A geometric proxy moves each end outward 0.2 mm and checks cell
clearance; this is not a simulation of bending. Retention at 0.8 mm lift excludes
end-contact pressure, so the curved lips must provide the capture. Checks also
cover empty space under the overhang, exported end-wall/bump positions and the
actual lip opening and height in the mesh.
These checks do not measure spring force, tape performance or print quality.

![Protected single-cell holder](images/protected-single-assembly.png)
![Side view showing the flush end and overhang](images/protected-single-side.png)
![Copper tape over the rounded bump and the outside positive mark](images/protected-single-contact.png)
![Outside negative mark on the flush end](images/protected-single-negative.png)

## Working short-cell curved holder

The latest retention proposal is **curved press-in lips on the holder itself**,
replacing the separate bars. Two 24 mm-long curved retaining sections per cell allow
the upper lips to flex for insertion/removal while the base stays fixed. Continuous
end walls provide backing for copper tape, with 1.2 mm relief gaps between the
curved sections and the ends. Keep
adjacent cells' flexing sections independent and round the entry/contact edges.
The diameter, opening, wall thickness and print material determine the grip;
use a small PETG fit trial after measuring the new cells.

![Curved-lip retention study, one occupied lane and one empty](images/snap-cradle-concept.png)

The [retention study](../../archive/battery-holder/snap-cradle.scad) uses the old 18 mm diameter as a
placeholder and retains the previous 66.8 mm length for illustration. The end
walls and copper bands are now included, but the study does not yet define the
protected-cell length, raised-cap contact fit, lift or thermistor-plug clearance.
The longer curved sections need a physical grip/removal trial.
Printable fit-test files for this geometry are linked below. They are not sized
for the new, longer protected cells.

### Curved-holder fit-test STLs

The user has confirmed that the reinforced curved holder works with the shorter
unprotected batteries. Keep this working version while developing the longer-cell
variant separately. This confirmation does not establish fit for protected cells.

After feedback that the earlier holders were flimsy, the curved walls are now
**1.6 mm thick** (was 1.2 mm) and the base **1.8 mm thick** (was 1.2 mm).
The inner curves remain concentric with the cells with 0.05 mm radial clearance;
extra shell thickness grows outward. The end walls remain 1 mm, preserving the
length and contact gap. The thicker sides will resist opening more; physical
grip, release force and durability still need a printed trial.

| Variant | Printable tray | Outside size, L × W × H |
|---|---|---|
| Single cell | [battery-1-snap-fit-test.stl](stl/battery-1-snap-fit-test.stl) | 66.8 × 21.3 × 14.8 mm |
| Two cells | [battery-2-snap-fit-test.stl](stl/battery-2-snap-fit-test.stl) | 66.8 × 43.4 × 14.8 mm |

Print one tray, flat base down and opening upwards. These include the curved
sides and both continuous end walls; the preview batteries and copper tape are
excluded. No separate bars are needed. Use the single-cell tray for an initial
PETG grip/removal trial before printing the double.

The plastic end-wall gap is **64.8 mm**, or **64.6 mm** with the illustrative
0.1 mm tape at each end. The cell diameter placeholder is **18 mm**. These are
short-cell fit tests, not final protected-cell holders; they do not include the
proposed raised base/overhang. The assembled cell reaches 19.8 mm above the base,
above the printed tray's 14.8 mm end walls. Physical grip, contact pressure and
print quality remain unverified.

Rebuild with `python3 battery-holder/scripts/build_snap_cradle.py` from the `parts/current` directory (`OPENSCAD` can specify the executable). The exporter checks
both files for a single connected, watertight solid, consistent winding and
the dimensions above before publishing them. It also checks seated-cell
clearance and geometric capture with the cells lifted 0.8 mm; this does not
simulate flexing or measure holding force.

The protected-cell version above uses a separate 67 mm base with a one-ended
overhang. The earlier two-cell raised layout was rejected because the required
height over the thermistor would prevent lid closure.

The user also proposes **diagonal placement for the single-cell version**.
Evaluate that alongside the raised/overhanging layout. Check the full cell,
contact walls, curved lips and insertion/removal access, not just the cell's length
against the area's diagonal. A rectangular screening check against the recorded
66 × 54 mm reservation finds that even a bare 68 × 18 mm rectangle fits only near
35.1°, while a 69 × 18 mm rectangle does not fit at any angle. The existing
66.8 × 21.9 mm tray envelope also does not fit diagonally within that strict
rectangle. These are envelope checks, not measurements of the new cell or proof
that all space beyond the reservation is obstructed. A diagonal design needs
the actual usable outline and new cell dimensions; do not assume it avoids a lift.

**The files and dimensions below are the previous short-cell design.** They
have not been revised for the new protected cells. The three-cell files are
retained as historical designs, not an option for this box.

## Previous short-cell design

One-, two- and three-cell holders with **rigid slide-through bars and far-end snap
catches**. The base stays fixed to the board while the bars slide out and the
cells lift out. The bars sit directly on the nominal battery tops.

![Two-cell holder with locking bars](images/two-cell-assembly.png)
![Far-end squeeze-release catch](images/two-cell-latch-detail.png)

## Print files

Print **one tray and two matching bars**. This design replaces both the early
slide-on rings and the intermediate U clips; reprint the tray and retainers.

| Cells | Tray | Bar (print two) | Assembled size, L × W × H |
|---|---|---|---|
| One | [battery-1-tray.stl](stl/battery-1-tray.stl) | [battery-1-bar.stl](stl/battery-1-bar.stl) | **66.8 × 24.9 × 22.2 mm** |
| Two | [battery-2-tray.stl](stl/battery-2-tray.stl) | [battery-2-bar.stl](stl/battery-2-bar.stl) | **66.8 × 44 × 22.2 mm** |
| Three — does not fit this box | [battery-3-tray.stl](stl/battery-3-tray.stl) | [battery-3-bar.stl](stl/battery-3-bar.stl) | **66.8 × 63.1 × 22.2 mm** |

Widths include the pull head and the protruding catch. The tray alone, including
outside strengthening ribs, is 21.9 / 41 / 60.1 mm wide. Mounting adhesive,
wiring and finger/tool access are additional. The three-cell version exceeds the
radar PCB's recorded 54 mm battery reservation and the user confirms it does
not fit this box. Protected-cell lift and closed-lid clearance remain unmeasured.

The [contact-fit piece](stl/battery-contact-fit.stl) matches the single-cell tray,
66.8 × 21.9 × 22.2 mm. It can be used with the single-cell bars. Its narrower
contact wall does not reproduce the stiffness of the larger holders.

## Insertion, locking and replacement

Place the cells in the holder, then push each orange bar sideways through the
aligned slots. The rounded leading underside helps avoid a sharp edge at the
wrapper. The two short prongs at the far end squeeze together as their ramps
pass through the wall, then snap outward. Their rear shoulders catch behind the
far wall and prevent the bar withdrawing. The pull head stops over-insertion.

To remove a bar, squeeze its **two far-end prongs together**, then pull the head
back through the slots. Approximately 0.9 mm movement per prong at the tip is
modeled. Only these short prongs flex; the main bar stays rigid. Remove both
bars before lifting the batteries out. Ease the copper contact walls if needed
rather than scraping a wrapper.

![Bars withdrawn and cells lifted with the base fixed](images/two-cell-service.png)

Allow side withdrawal travel of approximately **23.4 / 42.5 / 61.6 mm** for the
one-, two- and three-cell versions, plus space to grip the head and pinch the
far-end catch. Open the enclosure lid for lifting the cells. Verify both side
access and overhead access before permanently fixing the base down.

The floor and eight rib feet form a flat mounting surface. Nothing passes under
the tray. Use the chosen insulating adhesive/mounting pad; its thickness adds to
the installed height. No PCB-specific screw holes have been added. Keep adhesive
off the moving contact walls and bar paths.

## Height and stiffness

The floor is 1 mm thick, so an 18 mm-diameter cell reaches **19 mm** above the
mounting surface. Each bar's flat underside is also at **19 mm**: there is no
intentional gap above the battery and no designed compression of its wrapper.
The bar is 2 mm thick, making its top 21 mm high. The 22.2 mm-tall walls include
the slot clearance and roof. Real printer/cell variation still needs a fit check.

The bar is 6 mm wide. It passes through the outer walls and, on multi-cell trays,
through supports between cells. This limits each unsupported span to one cell.
The inside faces remain straight for vertical cell removal. External ribs stiffen
the outer walls without narrowing the battery lifting path. Rounded fork roots
reduce sharp stress concentrations; the catch has not been fatigue tested.

## Cell length and copper tape

The user reported cells **64 mm long × 18 mm diameter**, including their wrappers.
The first 65.8 mm-long print was about 1 mm tight and splayed at the ends. The
user then approved a **67 mm maximum outside length**. The current length is
66.8 mm, adding exactly 1 mm of internal spacing with a 0.2 mm nominal print margin.

The source keeps the original 64 mm report separate from a 1 mm empirical fit
allowance. The preview and clearance envelope are therefore 65 mm long; this is
not a new battery measurement. The relaxed plastic contact spacing is 64.8 mm,
or 64.6 mm after the assumed 0.1 mm copper-plus-adhesive at each end. A perfectly
64 mm cell in a dimensionally perfect print would have clearance; the actual
next print must establish contact pressure rather than assuming the proxy does.

Both end walls remain continuous, 0.8 mm thick, with 0.2 mm modeled movement
around the fit envelope. Stick one copper strip across the inside of each end
wall. Insulate it except at the intended terminal patches, especially near the
positive terminal's surrounding can. The illustrated 4 × 3 mm exposed patches
must suit the actual terminal geometry. Do not wrap tape around outside ends
or bond the end-wall relief gaps; both would defeat the length/flex allowance.
Route leads clear of the bar paths and make joints before installing cells.

Tape thickness, chemistry and terminal details remain unconfirmed. The user
originally described Ni-Cd cells. These are mechanical parts; they do not establish
charger compatibility, contact resistance or electrical pack qualification.

## Printing and physical checks

- Start with PETG, a 0.4 mm nozzle and 0.2 mm layers. Print at 100% scale.
  Use 0.4 mm line width for the 0.8 mm contact walls and 1.2 mm latch prongs.
- Print the tray floor down and bars flat as exported. The forks flex in the
  layer plane. The slot roofs have 6.4 mm bridges; inspect their underside and
  clear stray strands before insertion. No support material should occupy slots
  or the fork gap.
- Check bar motion and both catches on each bar before fitting live cells.
  Do not force a binding bar or a latch that fails to spring back.
- Check each actual cell fits, each bar rests lightly on it, and all contacts
  remain stable. Measure the loaded length: it must not exceed 67 mm.
- Dry-fit in the real box and replace the cells with the base held flat before
  bonding it down. Latch force, repeated release, warm-box creep, wrapper wear,
  electrical contact and mounting strength remain physical checks.

## Source and verification

The shared source is [src/battery_holder.scad](src/battery_holder.scad).
Set `cells=1`, `2` or `3`; parts include `tray`, `bar`, `contact-fit`,
`assembly`, `service`, `tape-preview` and `latch-detail`.

After geometry changes:

```sh
python3 battery-holder/scripts/build.py
```

Set `OPENSCAD=/path/to/openscad` if needed. The build uses OpenSCAD and Python's
standard library. [test/verification.json](test/verification.json) records:

- Connected, watertight printable meshes, envelope dimensions and flat mounting area.
- Contact spacing measured from the exported tray, continuous tape backing and clear end-wall relief.
- Clear seated cells/bars, individual far-end hook engagement and the head stop.
- Bar underside at 19 mm and each cell's contact within a 0.05 mm lift.
- Cell retention allowing the bar its full 0.2 mm upward slot clearance, plus slot-roof retention.
- Conservative swept clearance for the squeezed bars withdrawing sideways and cells lifting out above a fixed board.

The squeezed-fork and seated-contact-wall shapes are geometric proxies, not
force/strain simulations. A digital pass does not establish latch strength or
electrical contact. Tiny common-coordinate quantization below 0.000008 mm avoids
OpenSCAD 2021 CGAL seams; it does not change practical fit dimensions.

Refresh previews through the user's existing XRDP session:

```sh
DISPLAY=:10 python3 battery-holder/scripts/render.py
```

The earlier plain-bar illustration remains in `../../archive/battery-holder/` as a historical
concept. Use the current source and STLs above for the locking-bar revision.
