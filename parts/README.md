# Parts library

For a **new clipped B14 or B16**, go straight to the [two printer projects and plate numbers](../). Both projects contain the matching holders, mount and optional clips.

| Folder | What belongs here |
|---|---|
| [current](current/) | Current device sources, individual STLs, assembly instructions and special-purpose projects. Start with [clipped cases](current/sensor/keyed/), [RAK and bracket kits](current/sensor/print/), or [battery holders](current/battery-holder/). |
| [working](working/) | Fit studies and unfinished concepts. Keep these separate from print releases. |
| [archive](archive/) | Previous versions, comparison prints and superseded plate layouts. Use only to match an older build. |

## Maintaining the projects

Run build instructions for individual devices relative to `parts/current/` unless they specify a device directory. Keep related designs together here because the sensor shares the holder, logo and RAK sources.

From the repository root, run `python3 parts/current/sensor/keyed/all_plates.py` in the CAD environment to regenerate both top-level projects. This needs the Bambu Studio Flatpak. It verifies the mesh positions and project settings. The optional `--slice-check` runs additional local toolpath checks. Neither command sends a job to a printer.

Run `python3 parts/current/sensor/keyed/check_projects.py` to compare the kit contents without a slicer. It checks the six P105 combinations, both battery sizes, the FIT0600 pair and the optional plates using only Python 3.10 or later.
