# MarikoNode sensor · B14 and B16

Open the sensor project for your printer in Bambu Studio. The **printed slide-in timber bracket** has a separate plate beside it in the table. Choose **Open as project** to retain the named plates, reinforcement and brims. Use a 0.4 mm nozzle and textured PEI.

| Printer | Sensor plates | Printed timber bracket | Material | Solar mount |
|---|---|---|---|---|
| H2S | [MarikoNode-H2S.3mf](MarikoNode-H2S.3mf) | [H2S bracket plate](home-mount/Home-pole-mount-H2S.3mf) | ASA | P105 or FIT0600 |
| A1 | [MarikoNode-A1.3mf](MarikoNode-A1.3mf) | [A1 bracket plate](home-mount/Home-pole-mount-A1.3mf) | PETG | P105 |
| A1 mini | [MarikoNode-A1-mini.3mf](MarikoNode-A1-mini.3mf) | [A1 mini bracket plate](home-mount/Home-pole-mount-A1-mini.3mf) | PETG | Print the cradle and tall 45° sideways upright on a larger bed |

[Choose plates by angle and panel](../#h2s-and-full-size-a1--five-plates-for-a-clipped-case) · [A1 mini plate guide](../#a1-mini--current-parts) · [Assembly and CAD](../parts/current/sensor/)

**Dovetail solar mounts, 26 December 2026** · The cases and all upright variants now use broader stopped dovetails with solid posts.
[Current fit rebuild record](../parts/current/sensor/tree-solar/upright-fit-rebuild-validation.json).
The [earlier full-rebuild record](../parts/current/sensor/print/rebuild-validation.json) covers the unchanged separate RAK/bracket projects.

**Selected upright fit · number 2** · The full upright projects now use the
**two-bar foot 2** dimensions after the user reported it fitted easiest:
0.15 mm clearance per upper/lower face, 0.05 mm back relief and a 0.25 mm
nominal back gap. Existing undamaged dovetail cases are compatible.

The [socket and foot together](MarikoNode-Dovetail-fit-test-H2S.3mf) and
[foot-only H2S plate](MarikoNode-Upright-fit-test-H2S.3mf) use the selected fit.
Both parts keep their production print orientations. Remove the socket's
thin mouth membrane and trim the brims before assembly. Separate STLs:
[socket](MarikoNode-Socket-roof-test.stl) and [foot](MarikoNode-Upright-fit-test.stl).
The [marked comparison feet](dovetail-fit/) are retained for reference.
Full two-foot seating, retention and load testing remain outstanding.

**Home timber mount** · [One-piece slide-on mount](home-mount/) with a flat
back and four 5 mm holes for 4 mm wood screws. Fix it to upright timber about
100 mm wide. Its sliders replace the M10 bolt heads; an optional 6 mm keeper
stops the box lifting. Separate H2S, A1 and A1 mini projects and an STL are
available. These were rebuilt after the full rebuild for the flat-back revision.

For all three printers, start with **1** for B14 or **2** for B16. Add **3** for the lid and **4** for clips and two long mounting pins. Both panel stops are built into the cradle. On the mini add **5** for the B14 holder or **6** for B16. The larger printers include the holder with the case.

**Upgrading an existing case** · Plate **4** has the [reinforced long pins and antenna brace](../parts/current/sensor/tree-solar/reinforcement.png). Reprint the case and upright pair together when replacing earlier spring-catch sockets. Current undamaged dovetail cases accept the relieved feet. The cradle, upper pins, lid and clips are reusable. The revised [A3 trial sleeve](../parts/current/sensor/a3.md) is on **13** for H2S, **12** for A1 or **18** for A1 mini.

**Taller panel entrance lips** · Reprint only cradle **11** for P105 or **12**
for FIT0600 (H2S). The two stops are now 1 mm higher, reaching 3.5 mm above the
seat. Keep the existing uprights and pins. [Fit checks and assembly](../parts/current/sensor/tree-solar/)

**Battery holder repairs** require the matching base and top. The [solid legs](../parts/current/battery-holder/#solid-legs-and-recessed-catches) clip into recesses in the new base. For just the holder on the H2S, open the [B12/B14 two-cell](../parts/current/sensor/print/h2s/plates/B14-two-cell-holder.3mf) or [B16 three-cell](../parts/current/sensor/print/h2s/plates/B16-three-cell-holder.3mf) project.

The new feet do not fit earlier spring-catch sockets. Each upright can slide out until the cradle and both upper pins or bolts are fitted. Leave **Solid foot**, **Solid socket**, **Socket roof** and **Track reinforcement** enabled. Full-assembly fit and wind strength remain untested. [Assembly sequence](../parts/current/sensor/tree-solar/#assemble-away-from-the-bridge).

**Closer brim trial** · All enabled brims in the **H2S, A1 and A1 mini**
projects now use a **0.05 mm gap**, following reported bed lifting on H2S ASA.
H2S solar upright and cradle plates **5–12** use 8 mm outer brims. Other brim
widths and unbrimmed parts keep their existing settings. Open the updated
file as a project. Trim the brims after cooling; confirm flatness and brim
attachment on the next print. Reinforcement and geometry are unchanged.
[Trial details](../parts/current/sensor/tree-solar/#print)

**Commercial battery holder** · A separate [5 mm spacer trial](battery-spacer/)
has its own H2S, A1 and A1 mini projects and STL. It is 2 mm shorter after the
7 mm version proved too high. Check lower-component, radar-fitting and lid
clearance on the next print. The main projects retain their existing printed
battery holders.

**Socket roof print fix** · Each case socket now includes a thin break-away
membrane. Snip its middle, remove both halves and pare the edges flush before
inserting the uprights. The main case uses eight top layers instead of 90,
with reinforcement retained locally. Try the small
[H2S ASA test project](MarikoNode-Socket-roof-test-H2S.3mf) or
[test STL](MarikoNode-Socket-roof-test.stl) first. Existing dovetail uprights
are unchanged and can be reused.

For other slicers, download [individual STL parts](MarikoNode-STLs.zip) or [individual standard 3MF parts](MarikoNode-3MFs.zip). Both contain the same full-scale models, quantities and [settings guide](../parts/current/sensor/print/other-printers.md). Their folders follow the H2S numbering. They include the RAK holder and printed bench bracket.

**B16 vibration port · SENSOR ONLY / NO ETHERNET / NO PoE.** The A3 pod is a bench trial.
