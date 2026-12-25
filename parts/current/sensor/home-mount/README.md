# Home timber mount

A one-piece, flat-backed accessory for fixing the current B14 or B16 box to
upright timber. Four 5 mm clearance holes take 4 mm pan-head wood screws.
Two integral T-shaped sliders fit the box's rear tracks. The box lowers onto
them and rests on the closed track ends. An optional 6 mm keeper through the
case eyes and both slider roots stops it lifting off.

[Printer files and fitting guide](../../../../sensor/home-mount/) ·
[Editable OpenSCAD](mount.scad) · [CAD and slicing record](validation.json)

![Flat-backed mount, fitted B16 and rear face](../../../../sensor/home-mount/preview.png)

## Timber attachment

The continuous backplate is 98 mm wide, 58 mm high and 5 mm thick. Its rear
face is flat, with no V saddle. The overall depth is 35.1 mm. Use a flat
piece of timber about 100 mm wide. The screw centres form a 40 × 25 mm
rectangle: measured from the plate's left and bottom edges, the columns are
29 and 69 mm across and the rows are 21 and 46 mm up.

Use four 4 mm pan-head wood screws with heads or washers no larger than
10 mm diameter and a head/washer stack no higher than 4 mm. There is access
for a 10 mm diameter driver before fitting the box. The holes are not
countersunk. Screw length and pilot-hole size depend on the timber; allow
for the 5 mm plate. A 30 mm screw gives about 25 mm penetration. Tighten
until seated without crushing the printed plate.

The extended slider roots put the keeper axis 9 mm in front of the timber,
leaving 6 mm behind the nominal 6 mm pin. There are no strap slots on this
version. The existing `Home-pole-mount` filenames are retained so existing
links still work; these files now contain the flat-backed timber design.

## Box interface and keeper

Slider centres remain 75 mm apart. Each head is 19.2 mm wide in the existing
20 mm groove, with a 12.2 mm neck in the 13 mm throat. The 7.5 mm head depth
clears the 8.3 mm pocket. The matching 60° shoulders and separate 45° throat
roof are unchanged. These are the current Revision E tracks in
`src/mount.scad`, separate from the solar upright sockets.

The keeper axis remains X = −82 mm, Z = 6 mm in the case coordinates.
Its 7.6 mm wide bore accommodates the slider heads' fore-aft play. The flat
roof sits 0.8 mm above the nominal pin. Including the 0.5 mm radial clearance
in the case eyes, the box can rise about 1.3 mm before it is stopped.

Use an M6 × 150 mm bolt, two washers and a nyloc nut, or the bridge kit's
Ø6 × 150 mm keeper. The outer faces of the case eyes are 137 mm apart.
Run the nut up only until it touches: clamping the eyes together would bend
them. Fit the keeper when a solar panel is attached or the box could be
knocked upwards. Without it, the box is gravity seated and lifts off.

## Checks and rebuild

`build.py` checks a single watertight solid, the flat rear contact face,
5 mm backplate and clearance on an A1 mini including the 8 mm brim. It checks
both B14 and B16 case meshes at 57 positions over 56 mm of lift, capture
against downward, sideways and outward motion, keeper alignment and lift
stop, timber clearance, all four screw holes, screw-head clearance throughout
box insertion and driver access before the box is installed.

Saved projects stand upright with the plate and sliders on the bed. Five
walls, six top/bottom layers, 30% gyroid and an 8 mm brim are the initial
settings. The 5 mm screw-hole roofs and short keeper roof bridge without
added supports. The builder verifies embedded meshes and settings, slices
H2S, A1 and A1 mini projects, and rejects warnings and support paths.

From the repository root, use the existing CAD environment with NumPy,
Trimesh, Manifold3D, SciPy and Pillow, plus OpenSCAD and Bambu Studio Flatpak:

```sh
python parts/current/sensor/home-mount/build.py
python parts/current/sensor/home-mount/build.py --check-only
```

Set `OPENSCAD` if needed. `--work /absolute/cache/directory` preserves slicer
logs and toolpaths there; otherwise a new user-cache directory is used.
The accessory has separate projects; the main plate numbers are unchanged.

CAD clearance and successful slicing do not establish physical fit or
strength. Printed slide fit, keeper alignment, screw anchorage in the actual
timber, creep and outdoor loading remain untested. The previous V-saddle
section estimates do not apply to this backplate and its longer slider roots.
