# MarikoNode · choose your printer

Open **one file** from this folder in Bambu Studio. Choose **Open as project** to keep plate names, print settings and orientation. Both projects use a 0.4 mm nozzle, 0.20 mm standard layers, textured PEI and supports off. Review and slice only the plates you need.

| Printer | Open this file | Material | Panel choices |
|---|---|---|---|
| **H2S** | [MarikoNode-H2S.3mf](MarikoNode-H2S.3mf) | ASA | Voltaic P105 or DFRobot FIT0600 |
| **A1 mini** | [MarikoNode-A1-mini.3mf](MarikoNode-A1-mini.3mf) | PETG | Voltaic P105 |

**Check the fittings before printing a case.** B14 and B16 use a round 11.4 mm USB-C opening for the measured 11 mm thread. USB-C, the B16 RJ45 and the 6.5 mm antenna holes now have flush seats. Pair the new case with the [matching antenna clip](parts/current/sensor/keyed/upgrades/#clip-on-antenna-brace) from the same project. The [H2S fit plate](parts/current/sensor/keyed/upgrades/GA8005-USB-fit-H2S.3mf) includes an upright USB test wall and a [reducer and washer for an earlier D-shaped opening](parts/current/sensor/keyed/upgrades/#usb-c-retrofit).

**For the white parts, load white ASA for H2S plate 3 or white PETG for A1 mini plates 3 and 4.** These plates give you the face-down outline lid, eight lid clips, the antenna clip and an optional cable guide. The mini also includes four keys and two keepers for its split mount. Use your case colour for the rest of the standard build. Each plate uses one spool. No AMS is required.

Keep the saved layout on **H2S plate 3**. The eight lid clips sit in a row at the back, away from the door.

The **cable guide** is on H2S plate **3** and A1 mini plate **4**. If you want to skip it, disable just the object ending in `cable-clip.stl` before slicing. [Individual reprints](parts/current/sensor/keyed/upgrades/) are available separately.

The **B12/B14 two-cell holder** includes the USB plug pocket on the fixed base. Print **H2S plate 1** or **A1 mini plate 12** for the holder. The top lifts off without moving the wires. [Fit sample and base-only reprint](parts/current/battery-holder/#b12-and-b14--two-cell-base-with-usb-plug-pocket) · [Complete holder reprint for H2S](parts/current/sensor/print/h2s/plates/B14-two-cell-holder.3mf)

## H2S · four plates for a clipped case

Open [the 3D model](parts/current/sensor/tree-solar/Tree-solar.html) locally to see the plate numbers change with your choices. The two uprights clip straight into the case. The panel slides into a **one-piece cradle with curved retaining lips**. Both panel sizes use the [arched joint](parts/current/sensor/tree-solar/Tree-solar.html#joint) as standard. Its 45° slopes leave a 3.7 mm span above the middle finger. Existing uprights and pins fit both cradles.

| Choose one per row | Plate numbers |
|---|---|
| Case and matching battery holder | **1** B14, two cells · **2** B16, three cells |
| White parts | **3** lid and clips |
| One pair of uprights | Choose from the table below |
| Cradle including two pins and one panel stop | **11** Voltaic P105 · **12** DFRobot FIT0600 |

| Tilt and lid access | 15° | 25° | 45° |
|---|---:|---:|---:|
| Outward · lid exits at the back | 4 | 6 | 8 |
| Left or right · swap the short and tall sides | 5 | 7 | 9 |

The viewer opens on **B16, P105, 25° outward**. Print **2, 3, 6 and 11**. If a wall blocks the rear, lift the case off its bracket before removing the lid. To upgrade an existing clipped case with the same feet, print only the uprights and cradle.

**Keep the 0.08 mm layer bands on the curved lips.** Plate **10** tests both panel channels and **13** tests the pin joint. Check fit with your panel before printing the full cradle. [Assembly, lid access and bench checks](parts/current/sensor/tree-solar/). This mount has no verified wind rating.

## A1 mini · split mount

The one-piece cradles exceed the 180 mm bed. This project retains the split P105 rails.

| Choose | Plate numbers |
|---|---|
| One case and matching holder | **1 + 12** B14 · **2 + 13** B16 |
| All five common plates | **3** white lid · **4** white clips, keys, keepers and cable guide · **5** tall sides · **6** carrier · **7** upper frame |
| One riser plate, **print twice** | **8** 15° · **9** 25° · **10** 45° |
| P105 rail, **print twice** | **11** |

For a B16 with the P105 at 45°, print **2, 3, 4, 5, 6, 7, 13** once each and **10, 11** twice each. Keep the supplied orientations and leave brims off. The 177 mm shell has just 1.5 mm at each end. The 290 mm FIT0600 rails exceed the mini's bed diagonal.

## Optional plates

| Part | H2S | A1 mini |
|---|---:|---:|
| [B16 A3 slide-in RJ45 pod](parts/current/sensor/a3.md) · bench fit only, snip one web per catch | 14 | 14 |
| Front tree in a contrasting colour | 15 | 15 |

The same solar parts fit B14 and B16 on each printer. Each clip snaps on separately. Keep the direct gland route if you don’t need the cable guide. [Fitting the clips](parts/current/sensor/keyed/upgrades/) · [Assembly and lid removal](parts/current/sensor/tree-solar/) · [Bridge bracket](parts/current/sensor/bracket-fit.md)

## Looking for something else?

[Parts library](parts/) · [RAK mounts and bracket kits](parts/current/sensor/print/) · [Routers, battery holders and tools](parts/current/) · [Archived designs](parts/archive/) · [Work in progress](parts/working/)

The two projects above cover the current clipped B14 and B16. Specialised profiles and earlier builds remain separate. Run `./start-ai.sh` from this directory for a development session. See [project notes](CLAUDE.md) before editing designs.
