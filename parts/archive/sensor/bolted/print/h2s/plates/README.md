# Bolted MarikoNode · H2S print sets

**Printing the clipped B14 or B16?** Use the [combined H2S project](../../../../../../../sensor/MarikoNode-H2S.3mf) and [plate guide](../../../../../../current/sensor/keyed/#one-h2s-project).

For the **single-colour outline logo**, open [B14 outline](MarikoNode-B14-H2S-outline.3mf) or [B16 outline](MarikoNode-B16-H2S-outline.3mf) as a project in Bambu Studio. The tree is traced by a shallow groove on the underside of the print. No insert or filament change is needed.

Each project contains all three plates. Print each plate once. The original projects below have a deeper logo recess on plate 01. All other parts and positions are identical.

**Full-set test** — All four projects include two revised P105 rails on plate 03. The new ledge reduces vertical play on the frame to 0.5 mm in CAD before the side screws are fitted. Slide each rail onto the bare frame and check the screw holes line up before fitting the panel. The [fit sample and replacement rails](#alternatives-and-reprints) are separate projects and can be skipped for a complete print.

| Project | 01 · Case and recessed lid | 02 · 25° solar mount | 03 · P105 frame and rails |
| --- | --- | --- | --- |
| [B14](MarikoNode-B14-H2S.3mf) · 14 pieces | USB-C and LoRa, solid walls at Wi-Fi and RJ45 | Carrier, two shoes, two risers | Frame, two rails, two-cell holder and two seal joiners |
| [B16E2](MarikoNode-B16-H2S.3mf) · 14 pieces | USB-C, RJ45, Wi-Fi and LoRa | Carrier, two shoes, two risers | Frame, two rails, three-cell holder, two seal joiners |

[B14 layout](B14-layout.png) · [B16 layout](B16-layout.png) · [RAK holder project](../../../../../../current/sensor/print/h2s/rak-cage.3mf)

After pulling the repository on Linux or macOS, open the 3MF directly from `sensor/print/h2s/plates/`. Each project includes its meshes and settings. No STL import, preset installation or build step is needed.

[Print the one-page P105 assembly guide](P105-assembly.pdf) to pack with the eight solar mount parts and ten M3 × 16 screws.

**Print one of each ring.** The lower [carrier](../compact-carrier.3mf) on plate 02 has two raised ribs. It slides into the case shoes and takes the riser feet. The upper [frame](../compact-p105-frame.3mf) on plate 03 has the M3x16 mark. It sits on the risers and holds the panel rails. Both have open corners where the tracks cross.

Both bases have one solar opening and three solid spare pads. On **plate 03**, the battery base and contact frame print on the right. The two short flat pieces between them join the lid seal. Keep one as a spare. The [A3 bench-fit pod](../../../../../../current/sensor/a3.md) is separate. Re-slice the revised B16 plate 03 for an estimate.

**Battery holder.** Use the two-cell pair for B14 or the three-cell pair for B16. Fold the copper around both ends of each contact bar through the four matching 2.1 mm slots. The 2 mm end bars bring the frame to 73.8 mm overall. Use the updated base and frame together. The 6 mm wide, 0.1 mm thick contact is a modelling assumption. Check actual thickness, contact pressure and both catches with dummy cells before use. Align the keyed leg and polarity marks. [Holder details](../../../../../../current/battery-holder/README.md)

**Seal joiner.** Use 4 mm OD, 2 mm ID silicone tube. On a straight run, insert the tapered ends of one joiner 6 mm each way until the tube ends meet. Keep the broad faces parallel to the lid so the 1 mm thickness is in the compression direction. Check that the lid seats evenly and leak-test the empty case. The insert aligns the ends and does not by itself seal the seam.

Use **Open as project** to retain the H2S 0.4 mm printer, PolyLite ASA, textured PEI and 0.20 mm layers. Keep the layout and object settings. The lid prints logo down. The base has a separate 90-top-layer setting to fill the load-bearing stops. Supports are off. Check your spool assignment, then slice and review each plate before printing. Let it cool and clear the bed between plates. These are editable projects with no printer G-code.

See [slicer estimates](estimates.csv), [H2S setup and fit checks](../README.md) and the [hardware list](../../../../../../current/sensor/bom.md). Allow extra filament for calibration and purging. Supply the bracket, silicone tube, hardware, copper and cells separately.

Before a full case, try [Track and ports](Track-and-ports.3mf) with the same ASA settings. It prints the common M10 slot, an antenna seat and the USB-C and RJ45 openings in about 2 h 27 min using 37 g. Check for sag after cooling. The base bridges across the bolt stops at 30 mm/s. Only the lid uses a fixed bridge direction, 17° for the outline and 154° for the deep recess.

## Alternatives and reprints

- For the two long panel rails, try the [32 mm fit sample](P105-rail-fit.3mf) on the existing frame first (10.2 g, 56 min). Then print [both rails together](P105-rails-only.3mf) (123.5 g, 6 h 32 min). See [fit checks](../../../../../../current/sensor/p105.md#check-the-rail-fit-on-an-existing-frame).
- For another tilt, replace plate 02 with [15°](02-Mount-15.3mf) or [45°](02-Mount-45.3mf). [25°](02-Mount-25.3mf) is the standard plate.
- If only the two case attachments are missing, print [Shoes only](Shoes-only.3mf).
- For a single case plate, use [B14](01-B14.3mf), [B16](01-B16.3mf) or [B16 with four open cable entries](01-B16-four.3mf). Seal all open entries.
- To reprint plate 01 with the outline logo, use [B14 outline](01-B14-outline.3mf) or [B16 outline](01-B16-outline.3mf). If the base is already printed, use the [outline lid alone](../compact-lid-outline.3mf).
- For a flush two-colour logo, skip plate 01. Print the [B14](../r16/base-b14.3mf) or [B16](../r16/compact.3mf) base alone and the [two-colour lid](../r16/compact-lid-two-colour.3mf).
- For just plate 03, choose [B14](03-B14-frame-and-holder.3mf) or [B16](03-B16-frame-and-holder.3mf).
- For just the holder and flat joiners, use [B14 two-cell](../../../../../../current/sensor/print/h2s/plates/B14-two-cell-holder.3mf) or [B16 three-cell](../../../../../../current/sensor/print/h2s/plates/B16-three-cell-holder.3mf). The three-cell holder fouls J6 on B14.
- Reprint [the frame and rails](03-Frame-and-rails.3mf).
- The [16-part bracket](../../../../../../current/sensor/print/bracket-fit/h2s/bracket-16.3mf) uses a separate profile and is for supported bench tests only.

Regenerate from the `parts/current` directory with `python3 sensor/scripts/h2s_plates.py`. Add `--check-only` to verify and slice existing projects without rewriting them. Use the same dependencies as the [single-part projects](../../../../../../current/sensor/compact.md#h2s-projects).
