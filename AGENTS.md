# Working on r2-3dprint

The [print guide](README.md) and the printer projects and parts packs in [sensor](sensor/) and [router-heltec](router-heltec/) are what people use at the printer. Keep them consistent with the [current designs](parts/current/). [Studies](parts/working/) and [earlier designs](parts/archive/) have their own parts and assumptions. The [engineering notes](parts/archive/engineering-notes.md) preserve past measurements and trade-offs for reference.

Use the relevant device README for geometry, fit constraints and build tools. Choose checks that cover the change. In particular, distinguish CAD clearance and successful slicing from a physical fit, environmental or strength test.

## MarikoNode

- [B14 and B16](parts/current/sensor/) share the clipped lid. The H2S and full-size A1 use [uprights and a one-piece cradle](parts/current/sensor/tree-solar/). The A1 mini omits both cradles and the tall 45° side upright, which need a larger bed. The B16 vibration port carries sensor signals only. Preserve its warning and the [A3 bench trial](parts/current/sensor/a3.md) status.
- [Plate order and labels](parts/current/sensor/keyed/plate_plan.py) drive the printer projects, guide tables and viewer selections. Use stable keys for references. [Build and verification commands](parts/current/sensor/tree-solar/#rebuild) cover each printer and the two viewers.
- For physical changes, check the affected interfaces and printed orientations. Update the exports people actually use. Report which checks ran and any remaining bench tests.
