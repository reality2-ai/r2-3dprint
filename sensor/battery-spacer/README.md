# Commercial battery-holder spacer · 5 mm trial

Plain **60 × 34 × 5 mm** block with 2 mm rounded corners, for the reported
**75 × 40 × 20 mm** commercial two-cell holder. The footprint fits inside
the existing 60 × 41.5 mm printed two-cell base footprint. It is a separate
accessory; the main case projects retain their existing battery holders.

**5 mm trial, 29 December 2026** · The actual fit test found the earlier
7 mm spacer too high. This version is 2 mm shorter, with the same footprint
and plain top. Check component clearance as well as lid closure on the next
print. The [earlier 7 mm files](archive/7mm/) are retained for reference only.

| H2S · ASA | A1 · PETG | A1 mini · PETG |
|---|---|---|
| [Print project](Commercial-holder-spacer-5mm-H2S.3mf) | [Print project](Commercial-holder-spacer-5mm-A1.3mf) | [Print project](Commercial-holder-spacer-5mm-A1-mini.3mf) |

[STL for other slicers](Commercial-holder-spacer-5mm.stl) ·
[Parametric source](../../parts/current/battery-holder/src/commercial_spacer.scad) ·
[Build and slice checks](../../parts/current/battery-holder/commercial-spacer-validation.json)

Open **as a project**. Print flat, 0.4 mm nozzle, 0.20 mm layers, supports off,
four walls and solid fill. The projects use 40 top layers to fill the whole
5 mm block, plus an 8 mm outer brim with a 0.05 mm gap. Solid stock allows
blind pilot holes to be drilled at the actual fixing positions.

The top is deliberately plain: the holder's hole spacing and screw sizes
are not yet measured. Centre the holder over the block, mark its two holes,
then remove it before drilling suitable blind pilots. Use a depth stop and
limit pilot depth to **3 mm**, leaving at least 2 mm of unbroken plastic
underneath. Select screws whose
projection below the holder stays within the pilot depth. Check that their
heads do not interfere with the cells. Do this work away from the board and
with the batteries removed. Fit mounting tape to the spacer's underside.

**Dry-fit before permanent mounting.** The current case has 27.5 mm between
the board surface and lid underside. A 5 mm spacer, 20 mm loaded holder and
one 0.5 mm layer of tape total **25.5 mm**, leaving **2 mm nominal headroom**.
Thicker tape, underside projections and manufacturing tolerances use that
margin. The lower position must be checked against the board components;
the radar screw fittings still need to be avoided. Confirm the loaded holder
clears the components and fittings and the lid closes freely. Physical fit,
screw retention and durability of this 5 mm version remain untested.

Rebuild with the sensor CAD environment:

```sh
python3 parts/current/battery-holder/scripts/commercial_spacer.py --work /tmp/commercial-spacer
```
