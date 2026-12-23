# MarikoNode 73 mm bridge sensor

## Start here for the clipped B14 or B16

Open [MarikoNode-H2S.3mf](../../../MarikoNode-H2S.3mf) as a project. Print **five plates** for the curved-rail solar mount. Choose a shell, the white lid, the reinforced clips, one upright pair and one cradle. Keep the fine layers on the curved lips. Optional extras are the [A3 pod](a3.md) and the contrasting logo.

[Choose your plates by angle and direction](../../../) · [3D viewer](view/MarikoNode-73.html#Clipped) · [Assembly and lid access](tree-solar/) · [A1 mini split mount](../../../MarikoNode-A1-mini.3mf) · [Retrofits](keyed/upgrades/) · [Archive](../../archive/sensor/)

In **Main**, choose **B14** or **B16** and select **Mount** for the steel plate. **Printed Bracket** keeps your board selection. B16 includes the A3 bench trial pod. **RAK Holder** uses the shared steel plate.

The bridge mount is separate. See [bridge hardware](#bridge-hardware) for the printed test bracket and steel version.

## Bridge hardware

Use two [clamp plates](stl/bracket-fit/clamp-plate.stl) on the [printed bench bracket](bracket-fit.md). For steel use the [fabrication notes](vibration.md). The [RAK cage](rak-cage.md) uses the same mount. The [A3 vibration pod](a3.md) stays on the plate.

## Flat plate with four welded bolts

Use the [1:1 DXF](fabrication/welded-plate.dxf) with the
[plate blank](stl/shared/welded-plate.stl) and [assembly](view/MarikoNode-73.html#PrintBracket).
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

## Rebuild

See the [H2S solar mount](tree-solar/#rebuild) and [clipped case](keyed/#verification-and-rebuild) instructions.
