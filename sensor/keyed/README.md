# Captured solar mount • B14 and B16

[Assembled B16](../view/MarikoNode-73.html#Screwless) · [Assembled B14](../view/MarikoNode-73.html#ScrewlessB14) · [Exploded](../view/MarikoNode-73.html#ScrewlessExploded) · [Open the offline cutaway viewer](Keyed.html) · [Compare two keys](Key-comparison-H2S.3mf) · [Test a complete side](Keyed-fit-H2S.3mf)

This bench prototype replaces the single lower hook that let the side pieces tip away from the box. Each leg slides sideways under two opposing shoulders in the case. Each side piece has two release tabs. The carrier slides through both 88 mm guides with matching 45° faces. Four identical printable keys then lock the carrier to both sides. Both sides cannot slide off in the same direction.

The case, side pieces and carrier must be changed together. **The new feet do not fit the original integral-tab case.** The new case uses the eight thicker [ribbed lid clips](../quick-release/clip-test/ribbed.stl) with the [plain single-colour outline lid](../quick-release/stl/lid.stl). The seal and the four PCB screws are unchanged. The original projects remain separate.

## Start with the keys

[Key comparison plate](Key-comparison-H2S.3mf) · 4.9 g of ASA · 42 min

Open as a project in Bambu Studio. These bench plates use the H2S 0.4 mm nozzle, 0.20 mm Standard process, two walls, 15% grid, three bottom and five top layers. They keep the PolyLite ASA temperature and 9 mm³/s flow limit, with an outer brim. The case plate retains the logo bridge settings and the existing 90-top-layer override on the case body to fill the bridge bolt stops. No key or spring needs a special infill override.

The four small parts sit in one row. Slide the ridge into the guide and line up the holes. Remove all brim strands, especially between the fork tips. Try the original wide-slot key first. The **rightmost key with the narrower slot** is the new one. Insert each from the top until it seats, pull the joint sideways and lift the key by its head to release. Compare the resistance after several cycles. Stop if the fork whitens, cracks, remains bent or needs tools. The mount and full side test include only the new keys.

The slot narrows from 2.8 to 1.7 mm, leaving two 3.15 mm arms within the same 8 × 4 mm body. The split ends in a rounded root about 1 mm closer to the tips. The slide release springs are now 3.4 mm thick with extra material at the outer anchor. The guide, carrier and slot positions are unchanged.

## Test a complete side

The test uses the production side piece, two keys, a short carrier edge and a stand with the two case sockets at their actual spacing. Studio estimates 30.5 g and 2 h 01 min with the same Standard settings.

1. Remove the brim. **Snip out the thin vertical web at the open end of each socket** and trim the ends flush. Each 0.55 mm web supports the socket roof while printing. Check the two lips are clear. There are two webs on the stand and four on the full case.
2. Face the openings in the stand. Pull both release tabs just far enough to clear the socket faces. Line the flared feet up with the open ends of the slots. Slide them sideways approximately 8 mm to their stops and let both tabs drop behind the sockets.
3. **Test before adding the carrier.** Hold the stand down and pull the top of the side piece away from it. Check both feet stay captured, the tabs engage and the piece cannot walk sideways. Stop if either foot rolls out or a tab cracks or takes a set.
4. Slide the short carrier edge along the guide, ridge up, open end first. Seat the closed end against the stop. Both key slots should line up without force. Insert both keys from above until the heads sit on the guide. Check for rocking, upward movement and sideways withdrawal.
5. Lift the keys by the projecting ends of their heads. Slide the carrier back out. Pull both lower tabs clear and slide the side piece out sideways. Repeat the test several times. Keep the side piece and both keys for reuse if the fit is satisfactory.

## Full lower assembly

| H2S project | Contents | ASA | Estimate |
|---|---|---:|---:|
| [B14 shell](Keyed-B14-shell-H2S.3mf) | Case, outline lid and eight ribbed clips | 282.1 g | 12 h 25 min |
| [B16 shell](Keyed-B16-shell-H2S.3mf) | Case, outline lid and eight ribbed clips | 281.9 g | 12 h 30 min |
| [Common mount](Keyed-mount-H2S.3mf) | Two identical side pieces, carrier and four keys | 98.1 g | 4 h 27 min |

The H2S projects include the breakaway webs. The case STLs in this directory represent the cleaned part for fit checks. Use the [existing front tree](../integral/stl/front-inlay.stl) if wanted. Fit the silicone tube and the eight lid clips first. Seat each side piece independently, turning the second 180° around the upright axis. Slide the carrier from the front towards the bridge. Seat all four keys before installing risers. Remove the risers before pulling the keys.

The carrier retains the existing [integral riser](../integral/stl/beam.stl) tracks. Keep the pair from integral plate 2. The common mount project assumes you already have these two risers.

## Plate 3 · P105 panel and battery holder

Open one of these standalone projects in Bambu Studio. Each includes one upper frame, two identical rails, two identical keeper clips, both halves of the battery holder and two silicone tube joiners. One joiner is a spare.

| H2S project | Holder | ASA | Standard estimate | Previous Integral plate 3 |
|---|---|---:|---:|---:|
| [B16 panel](Keyed-B16-panel-H2S.3mf) | Three cells | 165.9 g | 7 h 11 min | 13 h 25 min |
| [B14 panel](Keyed-B14-panel-H2S.3mf) | Two cells | 160.4 g | 6 h 58 min | 13 h 01 min |

The time saving includes changing to the two-wall Standard process above with 15% grid, a 5 mm brim and supports off. The rail springs increase from 2.6 to 3.4 mm thick. The two removable keepers block the riser release tabs. Use the new frame and rails together. The old frame lacks the keeper pockets.

1. Clear the brim and check the slots around both springs. Fit the risers with their high ends towards the bridge. Hold their upper tabs down while sliding the empty frame towards the bridge. Let each tab return into its pocket.
2. **Fit the keepers before the solar panel.** Slide one onto each high end from the bridge side. The long arm follows the groove on top of the frame. The short jaw slips under the riser release tab. Check that both catches seat and the frame resists sliding back. See **Keeper** in the [cutaway viewer](Keyed.html).
3. Fit one rail to each long panel edge, turning the second rail 180° in the panel plane. Pull both springs outwards at their centres and slide the pair and panel together from the low end towards the bridge. Keep the cable clear. Check both square catches return fully as shown in **Rail spring**. Stop if either spring binds or stays bent.
4. To remove, support the panel, pull both rail springs outwards and slide the panel and rails off together towards the low end. Lift each keeper tip using the fingertip recess and slide it back towards the bridge. Depress the riser tabs to release the empty frame.

## Stiffness comparison

The [key model](key_check.py) compares in-plane deflection using the printed cross-section and the same assumed elastic properties as the [earlier study](../strength.md). It represents two perimeter walls as a 0.8 mm border and counts only the 1.6 mm combined skins in the interior, ignoring the grid. The ideal solid case is a separate sensitivity check. The assembly clearances and friction are excluded.

| Section | Side force per arm for a 0.52 mm pinch | Mean movement under a 40 N side load on one key |
|---|---:|---:|
| Original, Standard model | 6.20 N | 0.690 mm |
| Revised, Standard model | 9.64 N | 0.394 mm |
| Original, ideal solid | 7.16 N | 0.516 mm |
| Revised, ideal solid | 12.00 N | 0.270 mm |

The pinch calculation fixes the head and pushes the shoulders inwards. Actual thumb force also depends on the ramps and friction. The second test applies the earlier study’s comparison load to one side of the key while restraining the opposite side at the guide and shelf. Results use 0.08 mm mesh spacing. The revised Standard results changed by less than 3% between 0.12 and 0.08 mm. The calculation estimates stiffness only. It cannot give a failure load or establish that the two-wall shell and carrier retain the same strength as the heavier set.

## Verification and rebuild

The rigid CAD tests check seated clearances, opposite stops, tipping around three assumed pivot heights, travel with the lower lugs retracted, estimated tab and key tip motion, and nominal riser and cable clearance at 15°, 25° and 35°. The key and tab motion is approximate. These checks cannot predict print shrinkage, usable hand force, wear, sealing, fatigue or wind resistance. Keep the trial on the bench until physically verified.

Use the parent project's CAD environment and Bambu Studio Flatpak. Run from this directory after generating the integral and quick-release assets and the ribbed clip. Set OPENSCAD, PYTHON and NODE_PATH to override local defaults.

```sh
sh shell.sh
sh mount.sh
sh upper.sh
python3 check.py
python3 upper_check.py
python3 key_check.py
python3 plates.py --full
python3 panel_plates.py
python3 preview.py
sh ../scripts/preview/pack.sh
```

The pack script runs `web.py` to export both keyed GLBs and all joint sections for the main viewer. Rebuild the [bridge viewer](../scripts/preview/showcase/) afterwards to include the same B16.

The stiffness comparison uses scikit-fem, SciPy and Matplotlib. To regenerate a five-wall comparison set separately, run `python3 plates.py --full --heavy`.
