# MarikoNode 73 · Sliding solar mount load study

[Assembly notes](compact.md) · [Inspect interlocks](view/MarikoNode-73.html#Joints) · [Inspect slides](view/MarikoNode-73.html#Slides) · [Keeper eyes](view/MarikoNode-73.html#Lugs)

**Prototype only.** The revised keeper eye showed less local bending under
the same simulated load. The carrier flexed most with the panel facing
sideways. The shell was most sensitive at the lower stud contacts under
combined loading. Verify those areas and the printed keys before field use.
No physical or site wind test has been performed.

## Shell restrained at both pin holes

The current design uses one through-pin under both lower studs.
The padlock retains the pin axially. The original shell computations
still use the same two restrained bores. They omit bending of the shared
pin, unequal seating and the cross-hole. No load rating applies to the pin.

The model applies 80 N upwards at the panel centre. Three additional cases
combine that uplift with a 40 N horizontal force at Z = 190 mm. These are
comparison loads selected for the trial 180 × 200 mm panel. No gust speed,
safety factor or allowable load follows from them. Dead weight is omitted
from these uplift runs.

![Displacement and stress for the transverse uplift case](images/compact-strength.png)

| Load with 80 N uplift | Max travel at 2 / 1.5 mm grid (mm) | Peak stress at 2 / 1.5 mm grid (MPa) |
| --- | --- | --- |
| Vertical alone | 0.376 / 0.534 | 2.42 / 5.19 |
| 40 N towards bridge | 0.869 / 1.219 | 4.53 / 9.42 |
| 40 N away from bridge | 0.128 / 0.170 | 1.46 / 2.17 |
| 40 N along bridge | 0.704 / 1.041 | 5.39 / 11.94 |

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
| End shoe lip, 40 N uplift | 0.2492 | 2.36 |
| Ribbed carrier, 80 N uplift, panel slopes outwards | 0.0427 | 1.02 |
| Ribbed carrier, 80 N uplift, panel slopes along bridge | 0.3949 | 5.64 |
| 15° dovetail spacer, 40 N uplift | 0.0125 | 0.70 |
| 25° dovetail spacer, 40 N uplift | 0.0160 | 0.72 |
| 35° dovetail spacer, 40 N uplift | 0.0206 | 0.80 |

The eye meshes use a 0.5 mm grid, fix the cut at X = −69 mm and distribute a
downward load along the lower bore. The solar parts use a 1 mm grid.
The uplift models leave all retainer screws out. Each represents a separate
part after its running clearance has been taken up. Do not add the travel
figures or use them to infer the pull-out load.

- The shoe model holds both case keys and distributes 40 N under the 97 mm lip.
- The carrier model holds the two horizontal shoulders under the shoe lips.
  Each of the four active 45° faces receives 20 N upwards and 20 N across
  the track. The transverse components spread each channel and cancel in
  pairs. Both side slopes use the same two tracks for this symmetric load.
- The spacer model holds both dovetail flanks and applies 20 N upwards at
  each of the two panel fixings.

Adding the two ribs reduced simulated side travel from 0.726 to 0.395 mm
under the same 80 N load. At a coarser 1.5 mm grid, the ribbed carrier
gave 0.435 mm and 4.01 MPa sideways, and 0.054 mm and 1.23 MPa outwards.
Inspect the ends of the shelves, where the sideways stress peak remains
sensitive to the mesh. Uneven uplift could spread or twist the shoes,
which the fixed-shoulder model cannot predict.

## Retainer checks

The stops and screws still have to resist sliding along the tracks.
Separate trials apply 40 N to material around each tapped pilot, first
along the track and then along the screw axis. These loads are assumptions.

| Part | Along track, mm / MPa | Along screw, mm / MPa |
| --- | ---: | ---: |
| Upper shoe | 0.0563 / 4.17 | 0.9413 / 7.08 |
| 35° spacer | 0.0021 / 0.78 | 0.0023 / 1.03 |

The figures give maximum displacement and peak stress in the printed part.
The shoe bent most under axial pull, with peak stress at the lower key.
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

Run from the repository root after generating the compact STLs.

```sh
python3 -m pip install numpy scipy pyamg threadpoolctl vtk matplotlib
python3 sensor/scripts/strength.py --part uplift --step 2
python3 sensor/scripts/strength.py --part uplift --step 1.5 --output /tmp/mariko
python3 sensor/scripts/strength_plot.py /tmp/mariko
python3 sensor/scripts/strength.py --part eye --step 0.5
for p in shoe carrier; do
  python3 sensor/scripts/strength.py --part "$p" --step 1
done
for a in 15 25 35; do
  python3 sensor/scripts/strength.py --part beam --angle "$a" --step 1
done
```

Use `--part eye --shell path/to/previous.stl` for the earlier reference.
The separate `--part shell` is the historical gravity and corner-load
comparison, with the case seated on both upper studs. It does not model
the sliding solar mount. The solver checks resultants and relative residuals.
