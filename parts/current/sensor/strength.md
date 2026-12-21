# MarikoNode 73 · Sliding solar mount load study

[Assembly notes](compact.md) · [Inspect interlocks](view/MarikoNode-73.html#Joints) · [Inspect slides](view/MarikoNode-73.html#Slides) · [Keeper eyes](view/MarikoNode-73.html#Lugs)

**Prototype only.** The saved shell results cover the earlier M8 base. New runs use the R16 base. The shell, reversible shoes and carrier use the revised receiver positions and 88 mm lips. The panel loads and spacer results come from the earlier design. This study does not validate the P105 frame, edge rails or double-ended dovetail spacers.

The revised keeper eye showed less local bending under
the same simulated load. The carrier flexed most with the panel facing
sideways. The shell was most sensitive at the lower stud contacts under
combined loading. Verify those areas and the printed keys before field use.
No physical or site wind test has been performed.

## Shell restrained at both pin holes

The shell results use the standard compact base with one open solar
inlet and three solid drill pads underneath. These results predate the
underside corner screws and the eight skirt drains. The four-open version has
not been simulated.

The current design uses one through-pin under both lower studs.
The padlock retains the pin axially. The shell computations restrain
both bores. They omit bending of the shared
pin, unequal seating and the cross-hole. No load rating applies to the pin.

The model applies 80 N upwards at the panel centre. Three additional cases
combine that uplift with a 40 N horizontal force at Z = 190 mm. These are
comparison loads selected for the trial 180 × 200 mm panel. No gust speed,
safety factor or allowable load follows from them. Dead weight is omitted
from these uplift runs.

![Displacement and stress for the transverse uplift case](images/compact-strength.png)

| Load with 80 N uplift | Max travel at 2 / 1.5 mm grid (mm) | Peak stress at 2 / 1.5 mm grid (MPa) |
| --- | --- | --- |
| Vertical alone | 0.370 / 0.533 | 2.45 / 5.30 |
| 40 N towards bridge | 0.875 / 1.242 | 4.53 / 9.62 |
| 40 N away from bridge | 0.146 / 0.195 | 1.66 / 2.26 |
| 40 N along bridge | 0.693 / 1.029 | 5.46 / 12.08 |

The four receiver roofs receive distributed loads matching the total forces
and moments at the panel. The lid has no solar load applied. The upper
bolt tops can lift clear. Both lower lug bores are restrained vertically.
The model restrains fore-aft motion at the opposing stud bearing faces and
lateral movement at the upper slots. It assumes engaged restraints, with
no clearance or one-sided contact changes. Real parts can rock, unload
one eye, shift the bearing face or strike the pin. In particular the outward
load partly cancels the pitch moment of uplift in this idealisation.

Stress near the lower head more than doubled with mesh refinement in the
transverse case. This makes the location useful for inspection and the
peak unsuitable for sizing. Displacement is measured from the idealised
seated position. Any travel to engage a keeper must be added separately.

## Local comparisons

| Part and load | Max travel (mm) | Peak stress (MPa) |
| --- | ---: | ---: |
| Previous 8 mm keeper eye, 50 N | 0.0356 | 3.57 |
| Revised 14 mm keeper eye, 50 N | 0.0157 | 1.70 |
| End shoe lip, 40 N uplift | 0.2265 | 2.44 |
| Ribbed carrier, 80 N uplift, panel slopes outwards | 0.0438 | 1.04 |
| Ribbed carrier, 80 N uplift, panel slopes along bridge | 0.3947 | 6.19 |
| 15° earlier dovetail spacer, 40 N uplift | 0.0125 | 0.70 |
| 25° earlier dovetail spacer, 40 N uplift | 0.0160 | 0.72 |
| 35° earlier dovetail spacer, 40 N uplift | 0.0206 | 0.80 |

The eye meshes use a 0.5 mm grid, fix the cut at X = −69 mm and distribute a
downward load along the lower bore. The solar parts use a 1 mm grid.
The uplift models leave all retainer screws out. Each represents a separate
part after its running clearance has been taken up. Do not add the travel
figures or use them to infer the pull-out load.

- The shoe model holds both case keys and distributes 40 N under the 88 mm lip.
- The carrier model holds the two horizontal shoulders under the shoe lips.
  Each of the four active 45° faces receives 20 N upwards and 20 N across
  the track. The transverse components spread each channel and cancel in
  pairs. Both side slopes use the same two tracks for this symmetric load.
- The earlier spacer model holds both dovetail flanks and applies 20 N upwards at
  each of the two panel fixings.

With the revised shoe contacts, simulated side travel stayed near 0.395 mm
under the same 80 N load. The peak at the shelf end increased from 5.64
to 6.19 MPa on the 1 mm grid. At a coarser 1.5 mm grid, the ribbed carrier
gave 0.434 mm and 4.35 MPa sideways, and 0.054 mm and 1.26 MPa outwards.
Inspect the ends of the shelves, where the sideways stress peak remains
sensitive to the mesh. Uneven uplift could spread or twist the shoes,
which the fixed-shoulder model cannot predict.

## Retainer checks

The stops and screws still have to resist sliding along the tracks.
Separate trials apply 40 N to material around each tapped pilot, first
along the track and then along the screw axis. These loads are assumptions.

| Part | Along track, mm / MPa | Along screw, mm / MPa |
| --- | ---: | ---: |
| Upper shoe | 0.0709 / 5.43 | 0.7270 / 7.98 |
| 35° spacer | 0.0021 / 0.78 | 0.0023 / 1.03 |

The figures give maximum displacement and peak stress in the printed part.
The shoe has 2 mm screw head recesses, a 6 mm shelf and 76 mm receiver spacing.
At 40 N uplift, simulated lip travel fell from 0.2795 to 0.2265 mm and
the peak stress changed from 2.33 to 2.44 MPa. In the separate axial
pull trial, travel fell from 1.0680 to 0.7270 mm and peak stress from
9.42 to 7.98 MPa. These comparisons use the same 1 mm grid. Inspect the
key roots and check that the shelf stays clear of the lid during testing.
The shell comparison above retains the original 190 mm load height.
Neither trial models threads, screw bending or contact with the smooth
carrier pocket. Test screw pull-out and reverse sliding on spare samples
in a restrained fixture, then check the full-length rails and stops.

## Limits and physical checks

The solver uses fully integrated eight-node bricks and linear isotropic
elasticity with assumed modulus 1,500 MPa and Poisson ratio 0.35.
The STL volume is treated as solid. The model omits layer adhesion, infill,
defects, heat, creep, vibration, fatigue, ageing and water. Bolt preload,
thread pull-out, key contact, pin bending, padlock, panel backing, seals,
the bridge, welds and anchors require separate assessment.

1. Print the three joint samples and the receiver and key tests in their supplied orientations. Inspect
   the return lip and verify the blind M3 lock and sliding clearance.
2. Secure the assembly in a restrained bench fixture with a catch and dummy
   electronics. Install both the keeper and padlock. Record initial play.
3. Have the installation engineer determine the relevant site actions and
   test loads. Check uplift and lateral loading in all three directions,
   particularly the side-facing pattern and the tallest supports. Monitor
   the key lips, dovetails, both track shoulders, locking eyes and lid gap.
   Stop for slip, cracking, whitening or permanent deformation.
4. Check again after unloading and sustained exposure to the intended
   temperature. Verify gasket contact and leak-test separately. Assess
   independent retention and the actual bridge fixings before deployment.

## Reproduce

Run from the `parts/current` directory after generating the compact STLs.

```sh
python3 -m pip install numpy scipy pyamg threadpoolctl vtk matplotlib
python3 sensor/scripts/strength.py --part uplift --step 2
python3 sensor/scripts/strength.py --part uplift --step 1.5 --output /tmp/mariko
python3 sensor/scripts/strength_plot.py /tmp/mariko
python3 sensor/scripts/strength.py --part eye --step 0.5
for p in shoe carrier; do
  python3 sensor/scripts/strength.py --part "$p" --step 1
done
```

The historical spacer trials require the earlier flat-top meshes.
Use `--part eye --shell path/to/previous.stl` for the earlier reference.
The separate `--part shell` is the historical gravity and corner-load
comparison, with the case seated on both upper studs. It does not model
the sliding solar mount. The solver checks resultants and relative residuals.
