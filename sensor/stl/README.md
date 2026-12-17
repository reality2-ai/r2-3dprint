# MarikoNode print checklist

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

## 73 mm R16 case and accessories

Start with the [port sample](compact/r16/port-test.stl) and [gland sample](compact/fit-tests/compact-gland-test.stl). See the [bill of materials](../bom.md) for screws and the [assembly guide](../r16.md) for sealing and wiring.

| Assembly | Print once unless indicated |
| --- | --- |
| Base | Choose [one solar entry](compact/r16/base.stl) or [four open entries](compact/r16/base-four.stl) |
| Lid | [Recessed lid](compact/r16/compact-lid.stl) with optional [separate inlay](compact/r16/logo-inlay.stl), or the [two-colour H2S project](../print/h2s/r16/compact-lid-two-colour.3mf) |
| [A2 vibration pod](a2-pod/) | 1 body, 1 cap and 2 keys |
| [P105 solar mount](compact/solar/) | 2 shoes, 1 carrier, 2 matching beams (15°, 25° or 35°), 1 frame and 2 rails |
| [RAK cage](rak-cage.stl) | 1 for an existing RAK box, in place of the R16 case |

For H2S ASA, substitute [reinforced versions](compact/h2s/) wherever a filename matches the solar parts or [fit samples](compact/fit-tests/). The plain beam filename gives 25°. For a two-colour lid from raw STLs, load the [body](compact/r16/compact-lid-body.stl) and [tree](compact/r16/compact-lid-tree.stl) as parts of one object.

The [tall case](tall/) takes a bare radar board with an integral lens. The [shared meshes](shared/) show plate and gasket references.
