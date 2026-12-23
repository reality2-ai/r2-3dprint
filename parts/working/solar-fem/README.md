# Solar mount FEM study

[Interactive comparison](solar-fem.html) · [Current results](results.csv) · [Before reinforcement](baseline.csv) · [Load paths](../../current/sensor/tree-solar/loads.md)

**For choosing bench tests. No wind rating.** This screen uses the lighter one-piece panel cradles, pinned forks and four slide feet shared by B14 and B16. It considers each component separately. It cannot predict the pressure at which a catch releases or a layer separates.

## What to test first

- Pull the longer FIT0600 cradle upwards at its forward corners. The reinforced rails extend 5 mm farther inwards. The peak in the 1 mm model moved from about X34 to X26, immediately forward of the central lugs.
- Put the sideways 45° pair under a twisting load in both directions. At 1 mm mesh pitch the taller support moved 3.25 mm under its half of the FIT0600 load. The shorter one moved 2.30 mm and had the larger local stress, 8.34 MPa near its foot. The outward 45° antenna-side upright moved 1.07 mm with 4.18 MPa peak stress. These comparisons impose the same panel-normal pressure regardless of orientation.
- Inspect both fork pins for migration and the case slides for spreading. The pin model only examines bending between supports. It does not load the two retention barbs in the withdrawal direction. Losing one pin can release a whole side.
- In a guarded fixture, use a dummy panel and the actual printed case, clips, bolts and plate. Record corner travel, relative opening, slip and residual set during distributed loading, reversed loading, repeated corner pulls and hot conditioning. Stop on cracking, slip or permanent deformation. Have the bridge engineer specify site loads, margins, restraint and acceptance criteria. Use independent secondary retention from both the panel and cradle to steelwork.

## Reference results

An illustrative net uplift of 1,000 Pa acts normal to the full nominal envelopes of 223 × 148 mm and 280 × 150 mm, giving 33.004 and 42 N. The P105 uses the conservative fit envelope from the load note, slightly larger than its visible 221 × 146 mm laminate. A normal flat plate with air density 1.225 kg/m³ and a drag coefficient of 1.28 would see roughly this pressure at 129 km/h under the [NASA drag equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/effects-of-shape-on-drag/). This analogy gives no allowable speed. For a real site, bridge turbulence, angle of attack, lift, edge suction, site gust, shielding and dynamic response matter. See [NZTA Bridge Manual, wind loading](https://www.nzta.govt.nz/assets/resources/bridge-manual/docs-3rd-edition/Bridge-manual-pdf-new-pages-v3.4.pdf#page=56).

| Cradle, 1 mm mesh | Previous movement | Reinforced movement | Reinforced 99th percentile von Mises | Reinforced peak von Mises |
|---|---:|---:|---:|---:|
| P105 shared | 1.43 mm | 0.24 mm | 0.43 MPa | 0.96 MPa |
| P105 one edge | 2.78 mm | 0.47 mm | 0.74 MPa | 1.94 MPa |
| FIT0600 shared | 4.86 mm | 0.82 mm | 0.88 MPa | 2.01 MPa |
| FIT0600 one edge | 9.46 mm | 1.64 mm | 1.53 MPa | 4.05 MPa |

These are paired comparisons with the same grid pitch, load application and boundary conditions. The cradles and both 45° sideways uprights were rerun on two grids each. The unchanged pins and other upright meshes retain their previous runs. The 1.1 mm grid predicted about 13–15% more movement on the reinforced cradles with equal sharing. A single mesh pair cannot establish convergence. Stair-stepping matters at thin features and fixed restraints. Treat the peaks as indicators for inspection. Displacements are relative to the restrained areas. They cannot be compared directly to the lip overlap or added together to predict when the panel escapes. These runs used the earlier reinforced rails with two rear holes. The current cradles have solid rear shelves. Rebuilding with the current viewer will mesh the updated rails.

## Idealisation

- The solver takes the meshes and transforms directly from [Tree-solar.html](../../current/sensor/tree-solar/Tree-solar.html). It fills a Cartesian grid by cell centre, keeps the main face-connected component and assembles fully integrated eight-node linear hexahedra. The assumed solid isotropic reference has E = 1,500 MPa and ν = 0.35. Strain is infinitesimal. The calculation omits the actual H2S standard two-wall 15% grid and local solid modifiers, print direction, heat, moisture, fatigue, creep, latch preload, clearance, friction, panel stiffness, cables and loads on other surfaces. A uniform change in E inversely scales displacement under this prescribed force.
- Cradle lug bore neighbourhoods are fixed. The panel force acts on lower lip patches weighted by tributary length and corrected to give the panel centre of pressure at X = 18 or 47 mm. The one-edge sensitivity case transfers the same total force to a single rail.
- Each upright has two fixed slide pads and takes half of the panel load through three bearing zones. Signed reactions match the longitudinal moment. For side slopes the opposite tilt swaps and rotates the same pair. The pin has three narrow restrained sections at the finger centres and signed lug loads at ±16.5 mm. These are equivalent load patches, without a contact solver. No case wall or catch strength was calculated.
- Mesh names encode angle, direction and upright. D90 means outward and D180 means sideways. H0 is the positive-Y side. Pin0 is the common printed pin. The two component cases named P105 and DF use the respective panel forces. Stress is sampled at cell centres. The colour maps project maximum values through the thickness. Node movement in the tables is the largest magnitude in that part.
- The element passed a uniform axial patch test. A 20:1 cantilever with four elements across the section gave 5.109 mm versus 5.333 mm by Euler–Bernoulli theory. The net reaction imbalance was below 0.000001 N in all saved runs. These checks cover numerical implementation only.

## Reproduce

Run from this directory in an isolated environment with NumPy, SciPy, trimesh and PyAMG. The initial runs used 2.5.5, 1.18.1, 5.2.6 and 5.4.1 respectively.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python check.py
dir=$(mktemp -d)
script="$PWD/study_fem.py"
(
    cd "$dir" || exit 1
    set -e
    for h in 1.1 1; do python "$script" "$h" Frame DFFrame; done
    for h in .6 .5 .4; do python "$script" "$h" Pin0; done
    for a in 15 25 45; do
        python "$script" 1.5 "A${a}D90H0" "A${a}D90H1" "A${a}D180H0" "A${a}D180H1"
    done
    python "$script" 1 A45D180H1 A45D180H0 A45D90H0 A25D90H0 A15D90H0
    python "$script" 2 A45D90H0
)
python report.py "$dir"
```
