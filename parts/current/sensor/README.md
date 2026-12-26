# MarikoNode 73 mm bridge sensor

## Start here for the clipped B14 or B16

Open [MarikoNode-H2S.3mf](../../../sensor/MarikoNode-H2S.3mf) or [MarikoNode-A1.3mf](../../../sensor/MarikoNode-A1.3mf) as a project. For other slicers use the [STL pack](../../../sensor/MarikoNode-STLs.zip) and [settings](print/other-printers.md). Print **five plates** for the curved-rail solar mount. Choose a shell, the white lid, the reinforced clips, one upright pair and one cradle. Keep the fine layers on the curved lips. Optional extras are the [A3 pod](a3.md) and the contrasting logo.

[Choose your plates by angle and direction](../../../) · [3D viewer](view/MarikoNode-73.html#Clipped) · [Assembly and lid access](tree-solar/) · [A1 mini · current parts that fit](../../../sensor/MarikoNode-A1-mini.3mf) · [Retrofits](keyed/upgrades/) · [Archive](../../archive/sensor/)

In **Main**, choose **B14** or **B16** and select **Mount** for the steel plate. **Printed Bracket** keeps your board selection. B16 includes the A3 bench trial pod. **RAK Holder** uses the shared steel plate.

The bridge mount is separate. See [bridge hardware](#bridge-hardware) for the printed test bracket and steel version.

For home use, the [flat-backed timber mount](home-mount/) has two integral sliders
for the rear tracks and four 5 mm holes for fixing it to upright timber
with 4 mm wood screws.
It replaces the M10 mounting hardware and lifts off for servicing. An optional
6 mm keeper through the case eyes stops it lifting in a gust.

[Compare the printed surfaces in section](images/surface-details.png) at the case floor, battery stops and solar cradle. The [current upright view](tree-solar/dovetail-uprights.png) shows the solid posts and new dovetail sockets. Reprint the case and uprights together; keep the existing cradle and upper pins.

## Bridge hardware

Use two [clamp plates](stl/bracket-fit/clamp-plate.stl) on the [printed bench bracket](bracket-fit.md). For steel use the [fabrication notes](vibration.md). The [RAK cage](rak-cage.md) uses the same mount. The [A3 vibration pod](a3.md) stays on the plate.

## Flat plate with four welded bolts

Use the [1:1 DXF](fabrication/welded-plate.dxf) with the
[plate blank](stl/shared/welded-plate.stl) and [assembly](view/MarikoNode-73.html#Mount).
The DXF contains the outline, anchor holes and pod drills. The four bolt ends sit
on solid plate. The coordinates below are in mm from the bottom left,
viewed from the case.

| Feature | Dimensions | Horizontal centres | Heights |
|---|---|---|---|
| Flat blank | 210 × 70 × 8 | | |
| Top and bottom rows | Ø8.6 clearance for nominal M8 | 15, 45, 105, 165, 195 | 10, 60 |
| A3 pod | Ø2.5 drill, tap M3 × 0.5 through | 90, 120 | 15, 65 |
| End midpoints | Ø8.6 clearance for nominal M8 | 15, 195 | 35 |
| Four bolt ends | M10 × 40 with heads outwards | 67.5, 142.5 | 25, 55 |

Use two **30 × 60 × 3 mm clamp plates**, each with two Ø11 holes at X15 and Y15/45. The welded studs sit on 75 × 30 mm centres. The [keeper axis](view/MarikoNode-73.html#DrawingFit) is 13 mm towards the bridge from the printed track face that touches the clamp plate, and 6 mm above the case bottom. The Ø6 bar runs through the Ø7 printed eyes with 0.6 mm nominal clearance under the lower studs.

**Revision E** changes the tracks on the B14, B16 and RAK cage. Use the matching backplate, clamp plates and A3 sleeve. Keep the previous M10 bolts, nuts and keeper. The bridge anchor spacings are unchanged.

## Rebuild

See the [H2S and A1 solar mount](tree-solar/#rebuild) and [clipped case](keyed/#verification-and-rebuild) instructions.
