# MarikoNode 73 mm bridge sensor

## Start here for the clipped B14 or B16

Open [MarikoNode-H2S.3mf](../../../MarikoNode-H2S.3mf) as a project. Print **four plates** for the curved-rail solar mount. Choose a shell (1 or 2), the white lid and clips (3), one upright pair (4–12) and one cradle (14 or 15). Keep the fine layers on the curved lips. Use 13 to check the channel and 16 to test the pin. Optional extras are the [A3 pod](a3.md) on 17 and the contrasting logo on 18.

[Choose your plates by angle and direction](../../../) · [3D viewer](view/MarikoNode-73.html#Clipped) · [Assembly and lid access](tree-solar/) · [A1 mini split mount](../../../MarikoNode-A1-mini.3mf) · [Retrofits](keyed/upgrades/) · [Archive](../../archive/sensor/)

The bridge mount is separate. See [bridge hardware](#bridge-hardware) for the printed test bracket and steel version.

## Bolted case and RAK alternatives

[Bolted STL checklist](stl/) · [Bolted hardware quantities](bom.md) · [Bolted assembly](compact.md) · [All print options](print/)

**Bolted H2S print sets** · Open the [B14](print/h2s/plates/MarikoNode-B14-H2S.3mf) or [B16](print/h2s/plates/MarikoNode-B16-H2S.3mf) project in Bambu Studio. For the single-colour lid with a shallow logo outline, choose [B14 outline](print/h2s/plates/MarikoNode-B14-H2S-outline.3mf) or [B16 outline](print/h2s/plates/MarikoNode-B16-H2S-outline.3mf). Each contains three arranged plates for ASA. See [layouts, fit test and individual plates](print/h2s/plates/) or use the separate [RAK holder](print/h2s/rak-cage.3mf).

Choose one base for the factory DFRobot SEN0676. All three use the same lid, solar mount and bridge slides.

| Board | STL | H2S ASA | Openings |
| --- | --- | --- | --- |
| [B14](b14-inserts.md) | [base-b14](stl/case/base-b14.stl) | [base-b14](print/h2s/r16/base-b14.3mf) | USB-C, LoRa and solar. Continuous wall at Wi-Fi and RJ45 |
| [B16E2](r16.md) | [base](stl/case/base.stl) | [compact](print/h2s/r16/compact.3mf) | USB-C, LoRa, Wi-Fi, A3 socket and solar |
| B16E2 with three extra cables | [base-four](stl/case/base-four.stl) | [compact-four](print/h2s/r16/compact-four.3mf) | Same side ports and four open floor entries |

Use the [retrofit blanks](b14-inserts.md#retrofitting-a-b16-shell) only if you already printed a B16 shell for B14. The B14 USB-C socket needs its own harness. These are fit prototypes. Check physical seals and loads before field use.

For a **single-colour lid** with just the tree outline, use the [H2S project](print/h2s/compact-lid-outline.3mf) or [STL](stl/case/lid-outline.stl). It fits all three bases and prints logo down without an insert.

## Bolted P105 solar mount

Print **two [shoes](stl/solar/shoe.stl)** and **one [carrier](stl/solar/carrier.stl)** to attach the solar unit to the case. Rotate the second shoe 180° and slide the carrier under both lips. See the [eight-part print list](stl/solar/Print%20list.txt) and [slide view](view/MarikoNode-73.html#Slides).

## Bridge hardware

Use two [clamp plates](stl/bracket-fit/clamp-plate.stl) on the [printed bench bracket](bracket-fit.md). For steel use the [fabrication notes](vibration.md). The [RAK cage](rak-cage.md) uses the same mount. The [A3 vibration pod](a3.md) stays on the plate.

## Flat plate with four welded bolts

Use the [1:1 DXF](fabrication/welded-plate.dxf) with the
[plate blank](stl/shared/welded-plate.stl) and [assembly](view/MarikoNode-73.html#Bracket).
The DXF contains the outline, anchor holes and pod drills. The four bolt ends sit
on solid plate. The coordinates below are in mm from the bottom left,
viewed from the case.

| Feature | Dimensions | Horizontal centres | Heights |
|---|---|---|---|
| Flat blank | 208 × 72 × 8 | | |
| Top and bottom rows | Ø8.6 clearance for nominal M8 | 14, 44, 104, 164, 194 | 11, 61 |
| A3 pod | Ø2.5 drill, tap M3 × 0.5 through | 88, 119 | 16, 67 |
| End midpoints | Ø8.6 clearance for nominal M8 | 14, 194 | 36 |
| Four bolt ends | M10 × 40 with heads outwards | 67, 141 | 26, 55 |

## Recessed lid logo

The lid uses the [Heltec router lid's tree profile and depth](../router-heltec/src/router_heltec_case.scad).
The tree alone is 80 mm wide, centred between the solar feet and recessed
0.8 mm into the 3.2 mm lid. The remaining wall is 2.4 mm thick.

Print the [lid](stl/case/lid.stl) with the tree against the bed and both lips
growing upwards. Check the branch tips and bridging in preview. The
installed panel covers the tree from directly above.

For a contrasting colour, use the **same two print files as the Heltec
router** at 100% scale. The lid prints separately, without an insert.

1. Try the [root fit piece](stl/case/logo-root-fit.stl)
   first. It tests three root grips in the actual recess.
2. Print the [full router insert](stl/case/logo-inlay.stl)
   flat as supplied in a contrasting filament. Use 0.2 mm layers including
   the first layer. The first layer enters the recess first. The 1.2 mm tree
   sits 0.8 mm into the lid and stands 0.4 mm above it.

For a flush logo printed in one job, use the [two-colour lid](print/h2s/r16/compact-lid-two-colour.3mf).

## Rebuild

For the clipped version, see the [clipped rebuild instructions](keyed/#verification-and-rebuild).

For the bolted version, run from the `parts/current` directory with OpenSCAD on PATH or set `OPENSCAD`. Start with [sensor_box.scad](src/sensor_box.scad) and choose `base-b14`, `base` or `base-four`.

```sh
python3 -m pip install numpy scipy trimesh manifold3d
python3 sensor/scripts/build.py --check-only
python3 sensor/scripts/compact.py --check-only
python3 sensor/scripts/r16_case.py --check-only
```

See [regeneration instructions](compact.md#regenerate) for the projects and viewer. The [retired tall case](https://github.com/reality2-ai/r2-3dprint/tree/dc534bac10a9f9d6beb084cb55e4fbc8d8b6c501/sensor) remains in Git history.
