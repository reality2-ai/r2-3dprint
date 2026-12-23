# Load paths and limits

**Unrated bench prototype.** An interlocking CAD model and successful slicing do not establish a load capacity. There are four cradle lugs on two common transverse pins, plus four case feet. A single pin can release one complete side. The printed feet, the shell lips, the panel lips and the two fixed entrance stops all need checking. The earlier FEM comparison predates the drop-in stops. Test panel lift, twisting and release separately.

[Static FEM comparison](../../../working/solar-fem/) · [Interactive stress and displacement maps](../../../working/solar-fem/solar-fem.html)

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
| Outward 45° moment at case feet, N·m | 2.73 | 2.26 |

For a simplified two-reaction model of each side, the lug centres are at ±16.5 mm. For a side carrying fraction f of the load, the forward reaction is f F (0.5 + e/33) and the rear reaction is f F (0.5 − e/33). At equal sharing the larger panel gives +40.4 N and −19.4 N per side. Opposite signs indicate prying. Actual contact shifts between shoulders, fingers and pin. The one-side example is a sensitivity check only. None of these numbers are strengths or upper bounds.

For outward tilt the 45° reference height H at X=0 is 185 mm. The feet are centred near Z=42.5 mm and separated by 76 mm along X on each side. With the origin midway between all four feet, the magnitude of the pitch moment from the panel alone is F × abs((H − 42.5) sin(45°) − e) / 1000. At this angle the resulting opposing force couple across the two rows is about 36 N for the P105 and 30 N for the FIT0600, before superimposing the direct forces. Horizontal loads at the slide catches, torsion and side slopes require separate evaluation.

## Reinforced H2S comparison

The reinforced cradles have 12 mm wide continuous rails and a higher spine under the openings. The 45° sideways pair has broader transitions above the slide pads.

In separate solid reference models under equal load sharing, the 1 mm mesh gave these maximum movements at 1 kPa. The analysis used an earlier version with two small rear passages. The current cradles have solid rear shelves.

| Part | P105 before → after | FIT0600 before → after |
|---|---:|---:|
| Cradle | 1.43 → 0.24 mm | 4.86 → 0.82 mm |
| Short sideways 45° upright | 1.45 → 1.26 mm | 2.53 → 2.30 mm |
| Tall sideways 45° upright | 2.99 → 2.42 mm | 4.00 → 3.25 mm |

No retention or breaking load follows from these figures. Include an independent arrest test with the actual hardware and a representative dummy panel. See the [DROPS guidance on reliable securing](https://www.dropsonline.org/assets/documents/DROPS-Recommended-Practice-Mar2020Rev2.pdf#page=31).

## Before use on a bridge

- Establish site-specific wind actions and acceptance criteria with the bridge engineer. Include both pressure directions, edge suction, torsion, gust cycling, vibration, frame drag and the load from cables.
- Measure the strength of complete assemblies from the intended print process. Load a restrained dummy panel with distributed forces, then repeat with off-centre loading. Check the frame lips, split pin roots, lug bores, feet and case sockets. Repeat after temperature cycling and weathering. Printed material is direction dependent, as illustrated by [Polymaker's ASA data sheet](https://polymaker.com/wp-content/uploads/lana-downloads/PolyLite_ASA_TDS_EN_V5.4.pdf). Specimen strengths are not allowable part stresses.
- Provide independent secondary retention to the steelwork for both the panel and cradle. The hardware, attachments and ratings require engineering review.
