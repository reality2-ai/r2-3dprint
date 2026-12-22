# MarikoNode · choose your printer

Open **one file** from this folder in Bambu Studio. Choose **Open as project** to keep plate names, print settings and orientation. Both projects use a 0.4 mm nozzle, 0.20 mm layers, textured PEI and supports off. Review and slice only the plates you need.

| Printer | Open this file | Material | Panel choices |
|---|---|---|---|
| **H2S** | [MarikoNode-H2S.3mf](MarikoNode-H2S.3mf) | ASA | Voltaic P105 or DFRobot FIT0600 |
| **A1 mini** | [MarikoNode-A1-mini.3mf](MarikoNode-A1-mini.3mf) | PETG | Voltaic P105 |

**Check the fittings before printing a case.** B14 and B16 use a round 11.4 mm USB-C opening for the measured 11 mm thread. USB-C, the B16 RJ45 and the 6.5 mm antenna holes now have flush seats. Pair the new case with the [matching antenna clip](parts/current/sensor/keyed/upgrades/#clip-on-antenna-brace) from the same project. The [H2S fit plate](parts/current/sensor/keyed/upgrades/GA8005-USB-fit-H2S.3mf) includes an upright USB test wall and a [reducer and washer for an earlier D-shaped opening](parts/current/sensor/keyed/upgrades/#usb-c-retrofit).

**For the white parts, load white ASA for H2S plate 3 or white PETG for A1 mini plates 3 and 4.** These plates give you the face-down outline lid, eight lid clips, four solar keys, two keepers, the antenna clip and an optional cable guide. Use your case colour for the rest of the standard build. Each plate uses one spool. No AMS is required.

The **cable guide** is on H2S plate **3** and A1 mini plate **4**. If you want to skip it, disable just the object ending in `cable-clip.stl` before slicing. [Individual reprints](parts/current/sensor/keyed/upgrades/) are available separately.

## H2S · six plates for a new clipped case

| Choose | Plate numbers |
|---|---|
| One case and matching battery holder | **1** B14, two cells · **2** B16, three cells |
| All three common plates | **3** white lid and all clips · **4** tall sides and carrier · **5** upper frame |
| One pair of risers | **6** 15° · **7** 25° · **8** 45° |
| One pair of panel rails | **9** P105 · **10** FIT0600 |

For a B16 with the P105 at 45°, print **2, 3, 4, 5, 8, 9**. The side pieces on plate 4 already give the lid extra clearance.

## A1 mini · full-size parts on smaller plates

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
| [B16 A3 slide-in RJ45 pod](parts/current/sensor/a3.md) · bench fit only, snip one web per catch | 11 | 14 |
| Front tree in a contrasting colour | 12 | 15 |

Use the same sides for B14 and B16. Each clip snaps on separately. Keep the direct gland route if you don’t need the cable guide. [Fitting the clips](parts/current/sensor/keyed/upgrades/) · [Assembly and lid removal](parts/current/sensor/keyed/) · [Bridge bracket](parts/current/sensor/bracket-fit.md)

## Looking for something else?

[Parts library](parts/) · [Bolted cases and RAK mounts](parts/current/sensor/print/) · [Routers, battery holders and tools](parts/current/) · [Archived designs](parts/archive/) · [Work in progress](parts/working/)

The two projects above cover the current clipped B14 and B16. Specialised profiles and earlier builds remain separate. Run `./start-ai.sh` from this directory for a development session. See [project notes](CLAUDE.md) before editing designs.
