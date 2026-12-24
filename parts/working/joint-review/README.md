# MarikoNode joint review

25 December 2026 · B14 and B16 clipped cases with the scrolls removed from the solar uprights. This CAD review records the original measurements and the changes now in the [printer files](../../../sensor/) and [solar assembly](../../current/sensor/tree-solar/). Physical tests are still pending.

**Follow-up.** The image and tables below describe the parts before reinforcement. The [revised solar mount](../../current/sensor/tree-solar/) adds a local 2.6 mm crossbar at the antenna jaw, 2.8 mm pin arms through the lug and R0.65 upper key transitions. The [A3 sleeve](../../current/sensor/a3.md) has R0.6 slot ends. The battery holders and printed mock-up keeper remain unchanged pending physical checks.

On the revised pin, solid area in the forward lug increased from 30.88 to 35.20 mm². Repeating the FIT0600 transverse calculation at 0.5 mm pitch gave 0.031 mm maximum movement, down from 0.035 mm. The highest calculated stress between X13 and X25 fell from 3.32 to 2.64 MPa. The local peak near the outer restraint rose from 3.77 to 4.15 MPa. This does not establish a higher failure load.

In a separate squeeze comparison I restrained the pin at X7 and applied equal inward loads at the barbs near X38.5. Scaling to 1.15 mm movement per side required about 40–45% more force at 0.30 and 0.36 mm mesh pitch. The peak stress during this imposed movement also rose by about 10–11%. Check hand release, rebound and fatigue on a print before using these pins.

**Keep the simplified curves.** The main permanent pinch point is behind one antenna jaw. For panel retention, test the long pins and the shoulders above the slides first. No unintended single-line connection appeared in the main solar frames.

![Antenna clip and pin sections with the stress concentrations in the 45 degree sideways pair](joints.png)

## What to investigate first

1. **Long solar pins, both panels.** The round end of the slot starts at X13.6 in assembly coordinates, inside the forward cradle lug at X8.25 to 24.75. The section shrinks from 51.04 to 30.88 mm² across the two 2.5 mm arms. The split continues across the lug boundary into the outer finger. That leaves 61% of the area, which does not predict failure load. The existing slot has a rounded end. Before shortening the spring, check that both barbs can still be squeezed clear. If cracks appear, trial a narrower slot with a rounded root and check insertion force. One pin retains an entire side.
2. **Upright feet, especially 45° sideways.** The 7.82 × 16.68 mm neck at the socket has a substantial section. The highest local stress on the sideways pair was near its upper corners. The short side had the higher peak with FIT0600 and the tall side moved more. Inspect the 0.74 mm square retaining ledges for poor first strands, then watch for rocking or cracks above the key. Any further rounding should stay on the post side to preserve bearing contact.
3. **Antenna clip.** The off-centre jaw cuts the common crossbar down to 1.60 × 5.60 mm, about 8.96 mm². The opposite jaw has a bearing block behind it. The H2S toolpath still crosses the narrow section with at least four passes per layer. This is where I would add material first. Try a smooth local flare towards the gap between posts to reach about 2.5 mm, keeping the 14.3 mm jaw bore and antenna position. Check the squeeze path of the adjacent hook and lid clearance before adopting it.
4. **Two- and three-cell frames.** The long legs have continuous blades around 1.5 mm thick through the straight stem, with a 0.60 mm retaining flat over a 6.4 mm lug. The small flat is contact overlap. It is not the thickness of the leg. Check the inside of the toe and the root at the roof for separation during repeated battery changes. Keep the thermistor exit and copper paths open.
5. **A3 slide-in pod, bench trial only.** The two side catches run into the skirt beside square-ended slots. Across each blade just in from the root the section is about 2.6 × 9.8 mm. Only 2.5 mm separates the ends of the slots from the open rim. Check the corners during release. The 0.70 mm side rim of the seal groove sits on 1.95 mm of floor. The largest print concern is sag in the 38.6 mm wide skirt opening, followed by the jack pocket and 17.4 mm slide ceiling. The H2S path crosses the skirt at Z30.4. Check the floor and a dummy board slide freely after clipping the two temporary webs. No sealing or retention test has been performed.
6. **Printed bracket keeper, fit check only.** The Ø3.5 cross-hole in the Ø6 shaft leaves 1.25 mm on each side at the widest plane. On the flat-bottomed print the section falls from 26.0 to 8.44 mm². The hole is beyond the two eyes. Avoid levering on the tip with a padlock. The [metal keeper](../../current/sensor/src/mount.scad) is a separate part.

## Other sections checked

- **B14 and B16 shells.** The 0.55 mm strips on the receivers and the 0.48 mm strips on the A3 catches are removable print aids. Both shells first split in the screen when erosion consumed the 2.4 mm floor. The four board posts have broad flared feet. For example, the positive X and Y post on B16 measures 13.96 mm across at Z2.41 and 7.80 mm at Z10. The posts separating in that check reflect floor thickness.
- **Lid and accessories.** The outline lid and separate lid clips showed no split through the tested range. The optional cable guide lost two small tip regions at 1.1 mm erosion. The tree insert has fine decorative tips. Handle these gently until glued in place.
- **RAK cage and bracket.** No comparable narrow join appeared on the cage, gauges, studs, nuts, clamp plates or either version of the back plate. The split plate end tabs, printed threads and gasket joiner were screened for geometry only. The printed bracket is a bench mock-up.

## Support-free printing

Keep the supplied orientation and local solid settings. All 23 upright plate results across H2S, A1 and A1 mini reported successful slicing with no support material or plate warnings. The broad curves lie in the bed plane. The significant steep patches were the three pin roofs and four small retaining ledges on each upright. The short bridge widths are 4.50 mm outward and 4.01, 3.53 and 2.26 mm sideways at 15°, 25° and 45°. The steps out to the retaining ledges are the places to inspect for loose strands.

Keep the 0.16 mm shoulder bands and the 0.08 mm channel bands in the [cradle profiles](../../current/sensor/tree-solar/README.md). The H2S curved lip checks covered 18 P105 and 24 FIT0600 stations. The roof over the central finger has a 3.7 mm flat. Both frames retained a continuous internal core throughout the erosion check. Slicing cannot establish actual strand bonding or bridge sag.

## How the checks were made

[Section results for all 42 STL entries](sections.csv) · [Static calculations](solar.csv) · [Reference solver](../solar-fem/study_fem.py)

Each entry was a closed single solid. I compared adjacent horizontal sections at 0.20 mm intervals starting at Z0.10. No new island above 0.02 mm² lacked contact with the previous section. Narrow patches are separate regions of overlap above 0.015 mm² that disappear with a 0.4 mm inward offset. This uniform geometry scan does not simulate variable-height printing.

A separate 3D check sampled each part at 0.10 or 0.20 mm pitch. I removed material progressively by distance to the nearest empty voxel centre and counted face-connected cores larger than 0.2 mm³ at 0.1 mm steps through 1.2 mm. The first split identifies a candidate neck. A blank means no split detected before the limit or before the material disappeared. Other paths can mask a local weakness. Dimensions above come from sections and source geometry, not twice the split radius.

The static model applied an illustrative 1 kPa normal pressure. P105 gives 33.0 N and FIT0600 gives 42 N. Uprights share the load equally with the two inner slide pads fixed. The signed forces around the three holes preserve the panel offset. The cradles and pin were solved separately. For FIT0600, moving the full force onto one edge increased predicted cradle movement from 0.75 to 1.50 mm. Inspect the rail immediately ahead of the centre lugs as well as the lips. The pin calculation covers transverse bending only. It cannot predict barb release or spring fatigue. The section at the pin slot and the printed clips require physical tests. The model assumes a solid isotropic material with E = 1,500 MPa and Poisson ratio 0.35. It omits print anisotropy, infill, play, contact redistribution, latch release, gusts, fatigue and creep.

| 45° sideways, 1 mm mesh | Short side displacement | Tall side displacement | Short / tall peak stress |
|---|---:|---:|---:|
| P105 | 1.27 mm | 2.41 mm | 4.57 / 4.99 MPa |
| FIT0600 | 2.31 mm | 3.25 mm | 8.53 / 6.84 MPa |

Removing the scrolls changed calculated maximum displacement by less than 0.2% across the paired runs. Resolution matters more. Refining the 45° short side from 1.5 to 1 mm changed the FIT0600 peak from 6.05 to 8.53 MPa. Use these peaks to locate areas for inspection. There is no wind rating or verified safety factor.

In the CSV, D90 means outward and D180 means sideways. H0 is the antenna side and H1 the opposite side in the reference pose. DF denotes FIT0600. The before columns refer to the same rounded feet with scrolls. The pin used 0.5 mm elements after the 1.5 mm grid overestimated its volume by 14%. The accepted meshes were within 4% of solid volume. The axial patch and cantilever solver checks passed.

## Bench sequence

Use a restrained assembly on a bench with dummy cells and a dummy panel. Inspect the undersides of the ledges and bores before assembly. Check each latch independently, then seat both pins and mark the feet and pins so any movement shows. Check each panel corner in turn, then twist in both directions. Start with the longer panel on the 45° sideways pair. Inspect for pin migration, permanent set, whitening, cracks and loss of engagement after unloading and repeated release. Check again after a warm soak before considering field trials.

Snapshot SHA-256 prefixes are `207a97458583` for the STL pack, `5dab0f60983b` for the current solar viewer and `3bc7692cb2c4` for the comparison viewer.
