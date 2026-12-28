# Commercial battery-holder spacer · 7 mm

Plain **60 × 34 × 7 mm** block with 2 mm rounded corners, for the reported
**75 × 40 × 20 mm** commercial two-cell holder. The footprint fits inside
the existing 60 × 41.5 mm printed two-cell base footprint. It is a separate
accessory; the main case projects retain their existing battery holders.

**Actual fit test, 29 December 2026: the 7 mm spacer is too high.** This
supersedes the initial positive report. The files below retain the tested
7 mm version for reference; do not print another expecting the height issue
to be resolved. A shorter version awaits the required reduction and tape
measurement. Screw retention and durability have not been separately tested.

| H2S · ASA | A1 · PETG | A1 mini · PETG |
|---|---|---|
| [Print project](Commercial-holder-spacer-7mm-H2S.3mf) | [Print project](Commercial-holder-spacer-7mm-A1.3mf) | [Print project](Commercial-holder-spacer-7mm-A1-mini.3mf) |

[STL for other slicers](Commercial-holder-spacer-7mm.stl) ·
[Parametric source](../../parts/current/battery-holder/src/commercial_spacer.scad) ·
[Build and slice checks](../../parts/current/battery-holder/commercial-spacer-validation.json)

Open **as a project**. Print flat, 0.4 mm nozzle, 0.20 mm layers, supports off,
four walls and solid fill. The projects use 40 top layers to fill the whole
7 mm block, plus an 8 mm outer brim with a 0.05 mm gap. Solid stock allows
blind pilot holes to be drilled at the actual fixing positions.

The top is deliberately plain: the holder's hole spacing and screw sizes
are not yet measured. Centre the holder over the block, mark its two holes,
then remove it before drilling suitable blind pilots. Use a depth stop and
leave at least 2 mm of unbroken plastic underneath. Select screws whose
projection below the holder stays within the pilot depth. Check that their
heads do not interfere with the cells. Do this work away from the board and
with the batteries removed. Fit mounting tape to the spacer's underside.

**Dry-fit before permanent mounting.** The current case has 27.5 mm between
the board surface and lid underside. A 7 mm spacer, 20 mm loaded holder and
one 0.5 mm layer of tape use all of that nominal space. Thicker tape, underside
projections and manufacturing tolerances need additional clearance. The user
confirms the 7 mm lift clears the lower components, while the radar screw
fittings still need to be avoided when positioning the holder. Confirm that
the holder clears those fittings and the lid closes freely in your installation.

Rebuild with the sensor CAD environment:

```sh
python3 parts/current/battery-holder/scripts/commercial_spacer.py --work /tmp/commercial-spacer
```
