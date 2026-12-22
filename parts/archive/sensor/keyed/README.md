# Archived individual plates and fit trials

For a new build, use the [combined B14 and B16 project](../../../current/sensor/keyed/#one-h2s-project). The old sets group the parts differently. Their plate numbers only apply to these files.

The [12-plate split-rail project](MarikoNode-split-rails-H2S.3mf) preserves the last version with separate risers, keys and a carrier. The table below refers to this archive.

| Earlier project | Equivalent selection in the split-rail project |
|---|---|
| B14 or B16 shell with lid and clips | 1 or 2, plus 3 |
| Common mount | 4 |
| B14 or B16 panel with holder and joiners | The holder and joiners are on 1 or 2, the frame is on 5 and the P105 rails are on 9 |
| [Riser sets](Keyed-risers-H2S.3mf) | 6, 7 or 8 |
| [DFRobot rails](Keyed-FIT0600-H2S.3mf) | 10 |

For existing keyed cases see [retrofits](../../../current/sensor/keyed/upgrades/).

## Compare the keys

[Key comparison plate](Key-comparison-H2S.3mf) · 4.9 g of ASA · 42 min

Open as a project in Bambu Studio. These bench plates use the H2S 0.4 mm nozzle, 0.20 mm Standard process, two walls, 15% grid, three bottom and five top layers. They keep the PolyLite ASA temperature and 9 mm³/s flow limit, with an outer brim. The case plate retains the logo bridge settings and the existing 90-top-layer override on the case body to fill the bridge bolt stops. No key or spring needs a special infill override.

The four small parts sit in one row. Slide the ridge into the guide and line up the holes. Remove all brim strands, especially between the fork tips. Try the original wide-slot key first. The **rightmost key with the narrower slot** is the new one. Insert each from the top until it seats, pull the joint sideways and lift the key by its head to release. Compare the resistance after several cycles. Stop if the fork whitens, cracks, remains bent or needs tools. The mount and full side test include only the new keys.

The slot narrows from 2.8 to 1.7 mm, leaving two 3.15 mm arms within the same 8 × 4 mm body. The split ends in a rounded root about 1 mm closer to the tips. The slide release springs are now 3.4 mm thick with extra material at the outer anchor. The guide, carrier and slot positions are unchanged.

## Test a complete side

[Side test plate](Keyed-fit-H2S.3mf)

The test uses the production side piece, two keys, a short carrier edge and a stand with the two case sockets at their actual spacing. Studio estimates 32.1 g and 2 h 05 min with the same Standard settings.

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
| [Common mount](Keyed-mount-H2S.3mf) | Two identical side pieces, carrier and four keys | 101.9 g | 4 h 43 min |

## Plate 3 · P105 panel and battery holder

Open one of these standalone projects in Bambu Studio. Each includes one upper frame, two identical rails, two identical keeper clips, both halves of the battery holder and two silicone tube joiners. One joiner is a spare.

| H2S project | Holder | ASA | Standard estimate | Previous Integral plate 3 |
|---|---|---:|---:|---:|
| [B16 panel](Keyed-B16-panel-H2S.3mf) | Three cells | 166.0 g | 7 h 20 min | 13 h 25 min |
| [B14 panel](Keyed-B14-panel-H2S.3mf) | Two cells | 160.4 g | 7 h 05 min | 13 h 01 min |

From `sensor/keyed`, run `python3 plates.py --full` for the tests, shell and common mount, `python3 panel_plates.py` for the panel sets, `python3 direction_plates.py` for risers and `python3 fit0600.py` for the DFRobot rails. The five-wall comparison uses `python3 plates.py --full --heavy`.
