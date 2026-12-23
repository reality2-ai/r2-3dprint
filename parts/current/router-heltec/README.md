# Pi 3 / Heltec V4R8 router enclosure

[Printer projects and individual parts](../../../router-heltec/) · [Archived conversion and samples](../../archive/router-heltec/)

A separate variant of the [original router](../../archive/router/), using a Raspberry Pi 3,
Heltec WiFi LoRa 32 V4R8 with its factory screen cover, and a GPS accessory.
The case measures **140 × 144 × 34.4 mm** at the main lid surface. A rounded
rise over the internal USB-C plug brings the maximum to **35.2 mm**, excluding
cover flanges and connectors.

**If you have the raised-screen version with the 80 mm tree, reprint only the lid.**
Choose the [recessed display lid](stl/router-heltec-lid.stl) for a separate tree or the
[single-colour outline lid](stl/router-heltec-lid-outline.stl). The existing 1.2 mm
[tree insert](stl/router-heltec-logo-inlay.stl), base and cradle still fit in CAD.
Print flat with the USB pocket facing the bed and the tree facing up.
Check the plug with the lid resting freely before tightening the screws.

The latest Pi mounting positions, port access, recessed Mariko tree and reinforced
cover clip design are retained. HDMI and USB covers fit the aligned openings
described below.

**Digital prototype: a physical fit and temperature test is still required.**
The original `router/` design is unchanged.

![Fitted covers and electronics with the lid raised](images/assembly.png)
![Interior, including the two removable board holders](images/service.png)
![Closed enclosure with the protected screen visible](images/closed.png)
![Rear wall with symmetrical Wi-Fi and LoRa antenna mounts](images/rear.png)
![Bare rear wall showing the circular antenna bores](images/antenna-bores.png)

## Design

The Heltec sits on a removable cradle, with its USB-C connector facing the right
cable bay. Four long spring arms retain the PCB edges independently of the lid.
The user found even the first tighter cradle loose in PETG. The revised arms
are **2.0 mm thick** (up from 1.8 mm), and their upper contact faces are **25.0 mm
apart** (previously 25.2 mm) around the nominal 25.4 mm-wide PCB: **0.2 mm preload
per side**. The lower arms remain outside the headers; a 45° transition
moves the contacts inward only above the PCB underside. The hooked tips overlap
the edge by 0.8 mm relaxed, or 0.6 mm after nominal preload deflection, with only
0.05 mm initial lift clearance. The board now seats 0.9 mm higher to bring the screen into the lid opening.

The build checks each clip's seated contact and retention at 0.2 and 0.6 mm
lift, allowing intentional interference only at the PCB edges. Retention checks
shift the tips outward by the preload before testing; this approximates their
position, not spring force. **Reprint the Heltec cradle and your chosen lid** for the combined grip and
screen-height revision. The tighter PETG fit needs a physical trial: release the arms when
removing the board, and do not force the display. Parameters
`cradle_clip_preload`, `cradle_clip_thickness`, `cradle_clip_hook` and
`cradle_clip_lift_gap` control the fit if further tuning is needed.

Four hollow support pads clear the factory screen fasteners. The two GPS-end
pads have C-shaped seating faces: their connector reliefs remain open through
the top, removing the former unsupported caps. All four clips have 45° lower
ramps so the hooks grow out from the arms without flat overhangs. The build
checks the exported cradle's downward-facing surfaces for a minimum 45° slope,
as well as board retention and component clearance. The board seating height
is unchanged. The factory screen cover stays
fitted. The lid surrounds that cover with **0.3 mm clearance per side**; it does
not clamp the display or rely on the glass for retention.

![Revised cradle with sloping hooks and open rear seats](images/heltec-cradle.png)

The screen opening is **33.6 × 19.2 mm**. Using the user-measured **approximately
6.5 mm-thick USB-C plug**, the cradle now raises the board **0.9 mm** and puts the
screen cover top **0.3 mm below the lid surface**. The underside USB-C pocket is
**24 × 14 × 2.0 mm**, up from 22 × 13.2 × 1.35 mm. The local rise leaves
a **1.2 mm roof** above the plug. It does not change the screw seats, display
opening or cradle height. Both replacement lids have the relief.

With the modelled 20 × 12 × 6.5 mm plug centred on its connector, the roof
clears it by **0.95 mm**. This allows 1 mm at each side and an extra 3 mm
past the plug body for the cable exit. Check the actual strain relief and
bridge sag. At 0.20 mm layers, Preview should show the first bridge at
Z2.2 mm spanning the short direction of the pocket. Remove loose strands
before installing the lid.

![Cutaway through the raised screen and USB-C pocket](images/screen-section.png)

[Open the editable cutaway](test/screen-section.scad) to inspect both clearances.

The GPS holder sits at the Heltec expansion end, allowing the user's measured
**38 mm extension** from the Heltec PCB edge to the far end of the GPS. Its tray
holds an **18 × 16 × 7 mm** module, with the ceramic antenna facing upward.
A rear lip and removable two-screw bridge retain the module with clearance;
the cable leaves through the open end. The antenna's central face is uncovered.
No fragile snap fingers are used on the GPS holder.

Two rear antenna holes are at **X=28 and X=112 mm**, both **Z=20 mm**, so each is
28 mm from its nearest side. Both currently use **6.5 mm clearance holes** and
**4 mm reinforced panels**, with room for an 11 mm nut and 10 mm internal tail.
Each panel now has a **45° underside ramp** instead of an abrupt inward ledge.
The ramp grows 1.6 mm into the case over 1.6 mm of height, from Z=9.4 to 11 mm,
so the printer can build the reinforcement gradually. The flat nut/washer
seat, panel thickness, hole size and hole positions are unchanged. This revision
requires only a new base; physical print quality still needs checking.

![Inside view of the sloped antenna-pad undersides](images/antenna-ramps.png)

The bores use 128 segments, independently of the other geometry, keeping the
CAD facet error at about 0.001 mm radially. Printed ovality or a sagging upper edge
is a separate print-process issue; this resolution change addresses CAD facets.
The user reports oval/flattened holes after printing and currently uses a
0.6 mm nozzle. They will try slicer-generated supports on the next print.
Use local support enforcers at the two bores, permitting supports to start on
the model rather than restricting them to the build plate. See
[Prusa's bridging guidance](https://help.prusa3d.com/article/poor-bridging_1802).
Remove those supports before fitting the bulkheads; no sacrificial webs are
built into the STL.
The left position is for Wi-Fi; the right is for LoRa. Each hole diameter can be
adjusted independently to match the actual bulkhead. Confirm connector type and
usable thread length for each pigtail; the printed case has no RF connector threads.

The two USB sockets nearest Ethernet remain accessible with the lid closed.
The user measured a **15 mm-wide USB plug** that would not pass the previous
12.5 mm opening. The base now follows their hand-cut fix: remove the divider
between Ethernet and USB, and extend the USB edge **2 mm towards the corner**.
The joined opening is **36 × 22 mm**, spanning Y=6.25..42.25 and Z=6.4..28.4.
Both USB sockets are checked simultaneously with **16 mm-wide housings**.
The user's 15 mm plug has 0.75 mm nominal clearance on the corner side; the
16 mm test envelope has 0.25 mm. Socket positions have not moved.

The matching USB cover fills the USB area and the former divider gap, leaving
the **18.5 × 22 mm Ethernet opening** accessible with the cover fitted. Its
three hooked fingers grip the top, bottom and corner-side wall; there is no
clip or projecting flange on the Ethernet edge. The corner flange is 0.6 mm
wide to clear the stepped wall. The strengthened clip roots are retained.
The build checks each hook independently, clear space between clip roots,
and Ethernet insertion with the cover installed.

The other USB stack stays internal: upper socket for the Heltec cable, lower
socket free. Pi 3 has onboard Wi-Fi; the inherited nano-dongle envelope is
still checked. HDMI remains 22.8 × 12.6 mm, with its bottom aligned to power
at Z=7.4 mm and the 3 mm divider between them retained. Power and SD access
are unchanged. Reprint the **base and USB cover** for this revision; the HDMI
and SD covers, either lid, logo inlay and internal holders can be reused.
A cover fitted to the hand-trimmed base may need adjustment because its exact
cutback was estimated at 1–2 mm; the exported pair uses 2 mm.

![Aligned front and side openings, covers removed](images/ports.png)

## Optional contrasting logo inlay

The [80 mm tree](stl/router-heltec-logo-inlay.stl) is **1.2 mm thick**.
The matching recess is now **1.2 mm deep**, so the existing insert sits flush.
The previous 0.8 mm recess left 0.4 mm of the tree above the surface.
The new pocket leaves **1.2 mm of solid backing**. Its centre remains
X=53, Y=47.5 mm, clear of the USB pocket, screen, screws and outer edges.
If upgrading from the 40 mm tree, print both the 80 mm insert and its lid.

![Flush 80 mm tree and raised USB-C roof](images/logo-inlay.png)

The inlay remains one connected piece. Both it and the matching lid use the
original `tree` path from the supplied [mariko-sticker.svg](../mariko-sticker.svg).
The [tree-only SVG](references/mariko-tree.svg) preserves those cubic curves
verbatim, excluding the sticker lettering, ring and cutline. Its width is 80 mm
and height 88.322 mm. The CAD samples the curves to within 0.005 mm at this size,
without tracing a bitmap or refitting the artwork. Regenerate the shared profile
with `python3 scripts/import_logo.py`, then run the full build. Source provenance
is recorded in [logo-source.json](references/logo-source.json). The supplied
sticker, shared branding assets and other enclosure variants are unchanged.

The preview colours are illustrative; print it in your preferred
contrasting filament. Most edges retain **0.05 mm clearance per side**. Six small
grip spots retain **0.04 mm local interference** for a light press-fit. The first
0.2 mm has clearance to help it enter; the next 0.6 mm provides the grip. The grip
patches end 0.4 mm below the lid surface. This is a
friction fit with no undercut or snap catch; CAD interference does not guarantee
holding force with a particular printer or material.

Print **0.2 mm layers, including the first layer**: all six layers sit inside
the recess. Keep the flat seating face on the bed, with
no supports. Keep the original orientation; do not mirror it. Release the part
carefully and seat it by pressing the broad root and circular leaf ends rather
than bending the branches.

If the insert is too tight, lower `edge_grip` in
[src/logo_inlay.scad](src/logo_inlay.scad); try 0.02 mm or 0 for a glue-in fit.
If it is loose, try 0.06 mm. Regenerate the insert with
`python3 scripts/build_inlay.py` from this directory. A tiny spot of superglue
under a broad area remains an optional fallback; keep the film thin so it does
not prevent full seating. `proud_height` controls how far the face stands above
the lid; recess depth and tree size come from the main enclosure source.

The [inlay validation report](test/inlay-validation.json) checks the mesh,
the flush seating depth, clearance of the main outline, and small
intentional contact at each grip spot. It also checks there is no interference
elsewhere with the actual lid. The main build checks the 3 mm layout margin.

## Files and printing

### Heltec parts

- [Editable CAD](src/router_heltec_case.scad)
- [Base](stl/router-heltec-base.stl), [logo lid](stl/router-heltec-lid.stl) and [outline lid](stl/router-heltec-lid-outline.stl)
- [Editable outline lid](src/outline_lid.scad): same screen opening, screw holes and underside USB-C relief, with a 0.8 mm wide, 0.4 mm deep engraved tree
- [Heltec cradle](stl/router-heltec-heltec-cradle.stl)
- [GPS holder](stl/router-heltec-gps-holder.stl) and [retaining bridge](stl/router-heltec-gps-keeper.stl)
- [HDMI](stl/router-heltec-hdmi-cover.stl), [SD](stl/router-heltec-sd-cover.stl) and [USB](stl/router-heltec-usb-cover.stl) covers
- Optional [logo inlay](stl/router-heltec-logo-inlay.stl)
- [Validation report](test/validation.json) and [dimension provenance](references/dimensions.json)

Print the holders first to check the actual components before
printing the full enclosure. All exported parts sit on Z=0 in their print
orientation. Base cavity, cradle arms, GPS tray and port-cover clips point upward;
the lid prints with its recessed logo upward. The USB relief in the lid requires
a short bridge. The revised cradle removes the flat clip overhangs and rear
support ledges; inspect its 45° ramps in the slicer with your chosen material and
layer settings. Print fit and grip still need checking on the actual board.

Only when upgrading from the older low-screen cradle, **reprint the Heltec cradle
and either the logo lid or outline lid**. Reuse the base, port covers, GPS holder
and logo inlay. If upgrading from the older divided USB/Ethernet opening, also
use the matching revised base and three-sided USB cover; that earlier cover
is incompatible with the joined opening. The SD cover remains geometrically
identical to the original `router/` cover.
The user is printing the cradle in PETG. This latest grip adjustment needs a
physical trial; holding force and fatigue have not been measured. Start with the existing
router's 0.2 mm layers, 0.4 mm nozzle and four perimeters, then inspect the slicer
preview around the narrow support walls and spring roots.

![Matching HDMI, SD and USB covers, inside faces up](images/covers.png)
![Cradle, GPS tray and removable retaining bridge](images/holders.png)
![Optional outline lid with the same display opening](images/lid-outline.png)

## Assembly

1. Install both antenna bulkheads with their supplied nuts and washers. Keep
   pigtails clear of the screen and GPS antenna; verify connector compatibility.
2. Fit the Pi to its four posts using M2.5 × 6 mm screws. Fit the microSD card.
3. Screw the empty Heltec cradle to its two short base bosses using two
   M2.5 × 5 mm screws. The pilot holes are 2.1 mm; check thread fit in spare plastic.
4. Fit the Heltec, display up and USB-C toward the right cable bay. Gently spread
   the long arms and seat the PCB on the four support faces. Check that the factory
   screws, underside connectors and headers clear the supports. Release the arms
   to latch over the PCB edges, keeping force off the display.
5. Screw the GPS tray to its two tall base bosses using two M2.5 × 6 mm screws.
   With its antenna upward, tuck the GPS's far edge beneath the rear lip, then
   lower the connector end into the tray. Connect the lead without tension.
   Fit the retaining bridge with two M2.5 × 6 mm screws; it stops against its own
   posts, leaving clearance above the module.
6. Connect the internal USB data cable to the upper internal Pi socket and route
   it through the right bay to the Heltec. Current envelopes allow a 24 × 12 × 9 mm
   USB-A housing and a 20 × 12 × 6.5 mm USB-C housing. Only the USB-C thickness
   is user-measured; other cable dimensions and moulding centring remain
   provisional. Check the actual cable before tightening the lid.
7. Check the screen cover fits the lid opening freely. Close with six
   M3 × 10 mm screws. Install the port covers as needed. Add feet for floor airflow.

The Heltec is rotated 180 degrees in the case; adjust display orientation in the
application if needed. Thermal performance, GPS reception and Wi-Fi/LoRa antenna
routing require checks with the actual operating hardware.

## Measurements and tuning

The user confirmed the factory screen cover at **33 × 18.6 mm**, and **7.1 mm**
from Heltec PCB underside to the top of the display. They measured the GPS PCB at
**16 × 18 mm**, its complete connector-to-antenna stack at **7 mm**, and the plugged-in
assembly's extension at about **38 mm**. These override the generic GPS accessory
drawing. Other board positions come from the references listed in
[dimensions.json](references/dimensions.json).

The manufacturer's V4 STEP model omits the OLED and its cover, and is not an exact
populated V4R8 model. The drawing and STEP also differ on mounting-hole diameter.
The CAD therefore uses measured/display envelopes and support pads with 3.2 mm
clearance bores, rather than assuming a particular board fastening screw.
Verify screen position along the board and underside support-pad clearance on
the actual unit. No manufacturer CAD or PDF is redistributed here.

Useful top-level parameters: `screen_cover`, `screen_stack`, `screen_local`,
`screen_clearance`, `usb_c_plug_height`, `gps_size`, `gps_extension`,
`antenna_hole` and `wifi_antenna_hole`. Use the Customizer's `part` selector for
assembly, closed case, service access, separate holders or individual printable parts.
Rebuild all exports after changing parameters. Plug dimensions can affect both the lid and cradle heights.

## Build and verification

The Bambu Studio projects and the portable parts packs live in
[router-heltec](../../../router-heltec/). After exporting the CAD, run
`python3 scripts/projects.py` here in the sensor Python environment with
Bambu Studio Flatpak and `lib3mf` 2.5 installed. It slices all six plates per
printer and regenerates both archives. Use `--printer mini`, `--printer a1` or
`--printer h2s` for one printer or `--packs-only` for just the archives.

With OpenSCAD available:

```sh
cd router-heltec
python3 scripts/build.py
```

Or from the `parts` directory with the local tooling image:

```sh
docker run --rm --init --user "$(id -u):$(id -g)" \
  --mount type=bind,src="$PWD",dst=/work --workdir /work/current/router-heltec \
  r2-3dprint-tools:local python3 scripts/build.py
```

The build exports ten parts. Run `python3 scripts/build_outline_lid.py` for the
single-colour lid alone. The [outline report](test/outline-lid-validation.json)
compares the two lids. To check both meshes run `python3 scripts/check_lids.py`.
It samples the USB pocket depth, roof thickness, tree backing and screen area
directly from the meshes.

The full build checks for connected, watertight geometry and tests clearance
around the hardware, holders, antennas, display and cables. It checks closed-lid
USB insertion, HDMI/SD and Ethernet access, and each cover's preload and
retention. It also checks that the cradle and GPS retainers engage when
their boards are lifted, measures the aligned edges of the actual wall openings,
checks that previous port clearance is preserved, and compares the SD cover, Pi
mounts and unchanged
clip design against `router/`. Geometric retention does not establish
material strength or insertion force. The results apply to the simplified
envelopes and parameters in the source.
