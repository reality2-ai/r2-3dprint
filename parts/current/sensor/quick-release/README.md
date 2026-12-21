# Archived trial · MarikoNode 73 quick-release prototype

**For a new build, use the [current clipped H2S project and plate guide](../keyed/#one-h2s-project).** The instructions below refer to the earlier trial.

Open the [offline 3D viewer](../../../archive/sensor/quick-release/Quick-release.html) locally. Select **B14** or **B16**, drag to turn and scroll to zoom. **Clip section** cuts through the common side joint. **Exploded** shows how the solar assembly stacks. Colours identify the parts even when printing from one spool.

![Section through the lid, tube, rim and clip](section.png)

## Start with the two joints

[Quick-fit H2S project](../../../archive/sensor/quick-release/Quick-fit-H2S.3mf) · 9.1 g of ASA · estimated 58 minutes

One row has a 26 mm section of the rim and lid plus a C-clip. Try it first without the tube, then with a short piece of 4 mm OD, 2 mm ID silicone tube in the channel. The other row has the lower shoe, its matching socket and a split pin. Align the two rectangular slots and push in the pin until its head seats. Test release by hand. Stop if the plastic whitens, cracks, takes a permanent set or needs excessive force. Inspect the pocket roofs for sag and the gap between the pin legs for fused strands.

## Full H2S sets

| Choose one project | Ports | Cell holder | Estimated total |
|---|---|---|---|
| [B14](../../../archive/sensor/quick-release/Quick-B14-H2S.3mf) | USB-C and LoRa | 2 cells | 805.8 g, 42 h 36 min |
| [B16](../../../archive/sensor/quick-release/Quick-B16-H2S.3mf) | USB-C, LoRa, Wi-Fi and pod socket | 3 cells | 811.5 g, 43 h |

1. Base, outline-logo lid face down, eight identical side-printed clips and ten identical flat pins.
2. Two end shoes, one carrier and two 25° risers.
3. P105 frame, two panel rails, two halves of the battery holder and two flat tube joiners (one spare).

The H2S projects use one colour of ASA, 25% gyroid and supports off. Review the sliced paths in Bambu Studio with your filament settings. [Estimates by plate](../../../archive/sensor/quick-release/estimates.csv) · [Individual enclosure STLs](stl/) · [B14 GLB](../../../archive/sensor/quick-release/Quick-B14.glb) · [B16 GLB](../../../archive/sensor/quick-release/Quick-B16.glb)

Keep four M3 × 10 socket caps for the PCB and check their heads against the populated board. Fit the factory radar, panel connectors and PG7 gland with their own threaded hardware. The bridge mounting hardware and external vibration pod remain separate. Use a matched quick-release set throughout. The [screw-fastened enclosure](../compact.md) remains available.

## Fit and release

1. Work on the bench. Trial-fit the empty enclosure before fitting electronics. Lay the tube in the 5.4 × 3.2 mm groove with the flat joiner on a straight section. Seat the lid with the logo roots towards the bridge.
2. Squeeze the lid locally and push each clip inwards with its short lower toe in the blind pocket. Alternate opposite sides. Check all eight catches by hand and inspect the full perimeter for gaps. To release, squeeze the lid, ease the toe down past its detent and pull the clip outwards.
3. Slide the antenna shoe towards the bridge and the service shoe away from it. Insert one lower pin per shoe. Slide the carrier towards the bridge until both edges engage fully. Lock it through the upper centre of each shoe with two more pins.
4. Slide both risers towards the bridge to their stops and pin the feet from above. Slide on the empty upper frame and insert its two pins from above. Fit the panel and both edge rails as a unit. Lock the last two pins from the sides. The rails cover the frame pins.
5. Allow service slack in the direct solar lead through the floor gland. Support the panel and isolate power before opening. Remove the upper centre pins to slide the carrier away from the bridge, keeping the cable free of the tracks. Support the assembly beside the case. Remove both lower pins and reverse the shoe slides for clip access. Never pull against the terminals. Disconnect the leads inside and loosen the gland before separating the panel completely. Collect the loose pins and clips as you go.

## Design and validation

The eight clips spread the closing force around the tube, following the principle of [multipoint latching](https://files.southco.com/static/Literature/a8.en.pdf). A [draw latch](https://southco.com/en_au_int/resources/what-is-a-draw-latch) needs room for its lever. The clip projects 2.4 mm above the 73 mm lid, leaving 0.6 mm below the solar shelf. Its replaceable toe has a 0.45 mm detent. The nominal 0.05 mm take-up allows about 0.75 mm of tube compression before accounting for print error or flex.

The existing dovetails and other sliding shoulders carry lift. The split pins block sliding, a use similar to [quick-release locating pins](https://www.elesa.com/en/elesab2bstoreoc/quick-release-pins). These printed pins have no published load rating.

The CAD checks cover closed solids, nominal board outlines and mounting positions, the closed gasket, rigid catches, selected slide and pin withdrawal positions, antennas and panel clearance at 25° outward tilt. Component bodies in the viewer are illustrative. Internal wiring is omitted. Verify actual connectors, cable movement and finger access. The checks cannot predict snap force, hold-down force, fatigue, leakage or wind resistance. Test the empty case for leaks, check retention after repeated release and heat cycling, and qualify vibration and uplift before any field installation. No IP or structural rating is claimed.

## Rebuild

Use the parent project's OpenSCAD, Python CAD environment, preview dependencies and Bambu Studio Flatpak. Run from this directory. Set OPENSCAD and PYTHON to override the render executables. The viewer uses the dependencies in ../scripts/preview/node_modules or NODE_PATH.

```sh
sh render.sh
python3 verify.py
python3 preview.py
python3 trial.py
python3 plates.py
```
