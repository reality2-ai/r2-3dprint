# Parts library

For a **new clipped B14 or B16**, go straight to the [printer projects, STLs and plate numbers](../). See [sensor](../sensor/) and [Heltec router](../router-heltec/) for the current printer projects and individual parts.

| Folder | What belongs here |
|---|---|
| [current](current/) | Current device sources, individual STLs, assembly instructions and special-purpose projects. Start with [clipped cases](current/sensor/keyed/), [RAK and bracket kits](current/sensor/print/), or [battery holders](current/battery-holder/). |
| [working](working/) | Fit studies and unfinished concepts. Keep these separate from print releases. |
| [archive](archive/) | Previous versions, comparison prints and superseded plate layouts. Use only to match an older build. |

## Maintaining the projects

Run build instructions for individual devices relative to `parts/current/` unless they specify a device directory. Keep related designs together here because the sensor shares the holder, logo and RAK sources.

The [plate plan](current/sensor/keyed/plate_plan.py) sets the order and names in all three printer projects. See [build options](current/sensor/tree-solar/#rebuild) to update the tables, rebuild a single printer or slice all projects locally. These commands do not send a print job.

From the repository root, run `python3 parts/current/sensor/keyed/check_projects.py` to compare the saved 3MFs, guide tables and both viewers without a slicer. It checks all 24 H2S kits and the A1 mini parts using Python 3.10 or later.
