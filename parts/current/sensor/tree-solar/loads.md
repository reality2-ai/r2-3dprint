# Load paths and limits

**Unrated bench prototype.** An interlocking CAD model and successful slicing do not establish a load capacity. There are four cradle lugs on two common transverse pins, plus four case feet. A single pin can release one complete side. The printed feet, the shell lips, the panel lips and the rail stop all need checking.

## Opposing slides

The two uprights enter their case sockets from opposite directions. With both catches on each upright held clear, the model allows a 1 mm movement towards release on one side and shows a hard stop on the other. Reversing direction swaps those roles. The pinned cradle couples the sides. A twisting load can still push the two sides in opposite directions towards release. Test twisting in both directions and lifting each corner individually as well as loading the whole panel.

## Example static load

Use an illustrative uniform net pressure of 1,000 Pa normal to the panel. This is a sensitivity example, not an estimate for a particular bridge. Actual wind force depends on the site, gust speed, panel orientation, pressure distribution and flow around the bridge. See [NASA’s lift equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/).

| Quantity | P105 | FIT0600 |
|---|---:|---:|
| Panel area, m² | 0.033004 | 0.042 |
| Resultant F, N | 33.0 | 42.0 |
| Panel centre forward of pin group e, mm | 18 | 47 |
| Forward lug reaction per side, equal sharing, N | 17.3 | 40.4 |
| Forward lug reaction if one side carries F, N | 34.5 | 80.8 |
| Outward 45° tall moment at case feet, N·m | 3.52 | 3.26 |
| Outward 45° low moment at case feet, N·m | 2.73 | 2.26 |

For a simplified two-reaction model of each side, the lug centres are at ±16.5 mm. For a side carrying fraction f of the load, the forward reaction is f F (0.5 + e/33) and the rear reaction is f F (0.5 − e/33). At equal sharing the larger panel gives +40.4 N and −19.4 N per side. Opposite signs indicate prying. Actual contact shifts between shoulders, fingers and pin. The one-side example is a sensitivity check only. None of these numbers are strengths or upper bounds.

For outward tilt the 45° reference height H at X=0 is 218.64 mm on plate 8 and 185 mm on plate 10. The feet are centred near Z=42.5 mm and separated by 76 mm along X on each side. With the origin midway between all four feet, the magnitude of the pitch moment from the panel alone is F × abs((H − 42.5) sin(45°) − e) / 1000. On plate 8 the resulting opposing force couple across the two rows is about 46 N for the P105 and 43 N for the FIT0600, before superimposing the direct forces. Horizontal loads at the slide catches, torsion and side slopes require separate evaluation.

## Before use on a bridge

- Establish site-specific wind actions and acceptance criteria with the bridge engineer. Include both pressure directions, edge suction, torsion, gust cycling, vibration, frame drag and the load from cables.
- Measure the strength of complete assemblies from the intended print process. Load a restrained dummy panel with distributed forces, then repeat with off-centre loading. Check the frame lips, split pin roots, lug bores, feet and case sockets. Repeat after temperature cycling and weathering. Printed material is direction dependent, as illustrated by [Polymaker's ASA data sheet](https://polymaker.com/wp-content/uploads/lana-downloads/PolyLite_ASA_TDS_EN_V5.4.pdf). Specimen strengths are not allowable part stresses.
- Provide independent secondary retention to the steelwork for both the panel and cradle. A tether attached only to the plastic feet or solar cable cannot bypass their failure. No tether or tether rating is supplied with this study.
