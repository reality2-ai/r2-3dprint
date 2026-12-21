# MarikoNode bolted case and bridge hardware · STL checklist

**Printing the clipped B14 or B16?** Use the [combined H2S project](../../../../MarikoNode-H2S.3mf) and [plate guide](../keyed/#one-h2s-project).

## Bridge bracket for bench testing

**Print two [clamp plates](bracket-fit/clamp-plate.stl)**. Each spans a vertical pair of bolt heads and presses the case against them. The same plates fit the R16 case and the RAK cage. Both complete [bracket kits](../bracket-fit.md) include the pair.

| Part | Quantity |
| --- | --- |
| [Full backplate](bracket-fit/plate.stl) for H2S | 1 |
| A1 mini alternative to the full plate | 1 [centre](bracket-fit/centre.stl) and 2 [ends](bracket-fit/end.stl) |
| [Clamp plate](bracket-fit/clamp-plate.stl) | 2 |
| [Threaded stud](bracket-fit/stud.stl) | 4 |
| [Nut](bracket-fit/nut.stl) | 8, one lock nut and one clamp nut per stud |
| [Keeper pin](bracket-fit/pin.stl) | 1 |

Try the [thread sample](bracket-fit/check.stl) first. Use printed hardware only for supported bench tests. For the steel bracket see the [fabrication notes](../vibration.md), [backplate drawing](../fabrication/welded-plate.dxf) and [clamp plate drawing](../fabrication/pressure-strip.dxf) (cut two).

## 73 mm case and accessories

Start with the [port sample](case/port-test.stl) and [gland sample](fit-tests/gland-test.stl). See the [bill of materials](../bom.md) for screws and the [assembly guide](../r16.md) for sealing and wiring.

| Assembly | Print once unless indicated |
| --- | --- |
| B14 | [USB-C and LoRa only, one solar entry](case/base-b14.stl). No Wi-Fi or RJ45 blanks needed |
| B16E2 | Choose [one solar entry](case/base.stl) or [four open entries](case/base-four.stl) |
| Lid | [Single-colour outline](case/lid-outline.stl), [recessed lid](case/lid.stl) with optional [separate inlay](case/logo-inlay.stl), or the [two-colour H2S project](../print/h2s/r16/compact-lid-two-colour.3mf) |
| [A3 bench fit](a3-pod/) | 1 closed sleeve and 1 recessed socket floor. [Fit checks](../a3.md) |
| [P105 solar mount](solar/) | 2 shoes, 1 carrier, 2 matching beams (15°, 25° or 45°), 1 frame and 2 rails |
| [RAK cage](rak-cage.stl) | 1 for an existing RAK box, in place of the R16 case |

**To attach the solar unit to the case**, print two [shoes](solar/shoe.stl) and one [carrier](solar/carrier.stl). See the [solar print list](solar/Print%20list.txt). The default parts are reinforced for H2S ASA. Use the lighter [A1 mini solar parts](solar/a1-mini/) and [fit samples](fit-tests/a1-mini/) for PETG.

For a two-colour lid from raw STLs, load the [body](case/lid-body.stl) and [tree](case/lid-tree.stl) as parts of one object. The [shared meshes](shared/) show plate and gasket references.
