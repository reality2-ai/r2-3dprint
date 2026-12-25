# Home pole mount

A separate, one-piece accessory for the current B14 and B16 boxes. Two integral
T-shaped sliders replace the four M10 bolt heads in the rear tracks. The box
lowers over the sliders and rests on the closed ends of its tracks. An optional
6 mm keeper through the case's two existing eyes and a bore across the mount
stops the box lifting off. Without the keeper, gravity alone seats the box.

[Printer files and fitting guide](../../../../sensor/home-mount/) ·
[Editable OpenSCAD](mount.scad) · [CAD and slicing record](validation.json)

![Mount and transparent B16 on a 100 mm pole](../../../../sensor/home-mount/preview.png)

The mounting assumption is two straps or cable ties around an approximately
100 mm pole. The 120° V back accommodates a round pole; the two outer flat
lands also sit against a square post. The mount is 98 mm wide, 58 mm high and
46.04 mm deep. Slider centres are 75 mm apart. The plate is 5 mm thick, with
gussets at the slider roots. The printed part needs no bolts. The keeper is
one optional 6 mm pin or M6 bolt.

The head is 19.2 mm wide inside the existing 20 mm groove. Its 12.2 mm neck runs
through the 13 mm throat. The 7.5 mm head depth clears the 8.3 mm pocket. The
top has the matching 60° shoulder, while the stem clears the separate 45°
throat roof. These are the current Revision E tracks in `src/mount.scad`;
the small side sockets for the solar uprights are a different interface.

Four slots accept two straps at heights 21 and 43 mm above the case-bottom
datum. The lower strap sits above the keeper bore. Each slot is 4 mm across,
with 12 mm of straight-sided height and a short pointed roof. Use straps up to 10 mm wide and 2.5 mm thick to leave
feeding clearance. Run each strap across the front between its slot pair,
then around the pole. The saddle has 4 mm deep strap reliefs with 45° roofs,
so its contact faces do not pinch the strap against the pole. The tensioner stays beside or behind the pole, clear
of the box and its vertical insertion path.

## Keeper against lift

A fitted solar panel can lift the box in a gust. The
[illustrative 1 kPa case](../tree-solar/loads.md) gives 33 to 42 N normal to
the panel, while the complete unit weighs roughly 10 N (estimated from the
sliced parts, cells and panel, not weighed). Fit the keeper whenever a panel
is mounted or the box could be knocked upwards.

The bore follows the bridge mount's keeper axis: 13 mm behind the track face
and 6 mm above the case bottom, through both saddle ribs. It is 7.6 mm wide
to allow the 0.8 mm fore-aft play of the slider heads. Its flat roof sits
0.8 mm above a 6 mm pin. With the 0.5 mm clearance in the case eyes, the box
can rise about 1.3 mm before the pin stops it. The bore takes 1.8 mm from
the back of the plate, so a 2 mm rib across the front restores the section
below the lower strap.

Use an **M6 × 150 mm bolt with a nyloc nut and two washers**, or the bridge
kit's Ø6 × 150 mm keeper with its padlock or split pin. The outer faces of
the eyes are 137 mm apart. Each eye stands 5.5 mm clear of the mount, so run
the nut up until it just touches and leave it there. Clamping would bend
both eyes inwards.

The pin passes 2.7 mm in front of a Ø100 mm pole and well clear of a square
post. Below about Ø85 mm the pole reaches the pin: use the mount without the
keeper there, or pack the saddle.

## Section estimate

No strength test or FEM exists for this part. As a first screen, the plate
and both saddle ribs give a section modulus of at least 2,000 mm³ about the
horizontal axis, lowest at the upper strap slots. The keeper bore and front
rib leave that minimum unchanged. An illustrative 5.4 N·m pitch moment (the
1 kPa FIT0600 case at 45° plus the unit's weight) would put about 2.6 MPa
across the layers there if the mount spanned freely between the straps. The
pole supports it along its height, so the real figure should be lower. At
100 N of lift the M6 pin sees about 100 MPa in bending at its thread root.
Each case eye then carries 50 N, the load in the
[earlier eye study](../strength.md#local-comparisons), which gave a 1.7 MPa peak. These are hand estimates for choosing bench
tests, without print defects, creep or fatigue. Strap grip on the pole is
the likelier limit and is unmeasured.

## Checks and rebuild

`build.py` exports the STL, checks both current case meshes at 57 positions
over 56 mm of lift, and verifies that the seated heads resist sideways and
outward displacement and stop further downward movement. For the keeper, it
checks that a 6 mm pin runs freely through both case eyes and the bore across
the full fore-aft play, clears both straps and both posts, and meets the roof
within 1.2 mm of lift. It also checks a
nominal Ø100 mm pole, a 100 mm square post, the front strap spans, a single
watertight solid and clearance on an A1 mini bed including its brim.

The saved projects use the same upright orientation as the STL. The bottom
edges of the plate, saddles and sliders all start on the bed. Five walls,
six top/bottom layers, 30% gyroid and an 8 mm brim provide the initial print
settings. The short pointed slot roofs require no added supports. The builder
checks each embedded project mesh and settings, slices all three printer
versions, and rejects plate warnings and support paths.

From the repository root, use the existing sensor CAD environment with NumPy,
Trimesh, Manifold3D, SciPy and Pillow, plus OpenSCAD and Bambu Studio Flatpak:

```sh
python parts/current/sensor/home-mount/build.py
python parts/current/sensor/home-mount/build.py --check-only
```

Set `OPENSCAD` if needed. `--work /absolute/cache/directory` preserves slicer
logs and toolpaths in a chosen directory. The default also keeps them in the
user's cache. This accessory has separate projects and does not change the
main project's stable plate numbers or solar parts packs.

Physical slide fit, keeper alignment through all three bores, strap grip on
the actual pole, retention, creep and strength still need checking. This is a home-use prototype, with no verified
outdoor, wind or overhead load rating.
