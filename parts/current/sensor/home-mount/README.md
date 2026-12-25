# Home pole mount

A separate, one-piece accessory for the current B14 and B16 boxes. Two integral
T-shaped sliders replace the four M10 bolt heads in the rear tracks. The box
lowers over the sliders and rests on the closed ends of its tracks. Lift it
straight up to remove it; this design has no latch against upward withdrawal.

[Printer files and fitting guide](../../../../sensor/home-mount/) ·
[Editable OpenSCAD](mount.scad) · [CAD and slicing record](validation.json)

![Mount and transparent B16 on a 100 mm pole](../../../../sensor/home-mount/preview.png)

The mounting assumption is two straps or cable ties around an approximately
100 mm pole. The 120° V back accommodates a round pole; the two outer flat
lands also sit against a square post. The mount is 98 mm wide, 58 mm high and
46.04 mm deep. Slider centres are 75 mm apart. The plate is 5 mm thick, with
gussets at the slider roots. The printed assembly has no bolts or separate pins.

The head is 19.2 mm wide inside the existing 20 mm groove. Its 12.2 mm neck runs
through the 13 mm throat. The 7.5 mm head depth clears the 8.3 mm pocket. The
top has the matching 60° shoulder, while the stem clears the separate 45°
throat roof. These are the current Revision E tracks in `src/mount.scad`;
the small side sockets for the solar uprights are a different interface.

Four slots accept two straps at heights 11 and 40 mm above the case-bottom
datum. Each slot is 4 mm across, with 12 mm of straight-sided height and a
short pointed roof. Use straps up to 10 mm wide and 2.5 mm thick to leave
feeding clearance. Run each strap across the front between its slot pair,
then around the pole. The saddle has 4 mm deep strap reliefs with 45° roofs,
so its contact faces do not pinch the strap against the pole. The tensioner stays beside or behind the pole, clear
of the box and its vertical insertion path.

## Checks and rebuild

`build.py` exports the STL, checks both current case meshes at 57 positions
over 56 mm of lift, and verifies that the seated heads resist sideways and
outward displacement and stop further downward movement. It also checks a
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

Physical slide fit, strap grip on the actual pole, retention, creep and
strength still need checking. This is a home-use prototype, with no verified
outdoor, wind or overhead load rating.
