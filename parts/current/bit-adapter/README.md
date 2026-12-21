# ¼-inch to 4 mm screwdriver bit adapter

The **6.35 mm (¼-inch) male hex** slides into the electric screwdriver. The **4 mm female hex** accepts a precision bit. Both sizes are across flats. The design assumes a plain push-in socket and an 18 mm straight section on the 28 mm bit. The two full adapters hold 13 mm of that section, leaving 15 mm exposed.

![CAD view of the fit gauge, compact adapter and slim extension with an illustrative bit](preview.png)

[Open the H2S ASA project](bit-adapter-H2S.3mf) in Bambu Studio. Start with plate 01, then choose the adapter for the job. The steel bit in the picture is illustrative.

| Plate and STL | Purpose | Overall length | ASA | Slice estimate |
| --- | --- | ---: | ---: | ---: |
| [01 Fit test](fit-test.stl) | Short sample of both interfaces | 19.6 mm | 1.2 g | 32 min |
| [02 Compact](compact.stl) | Exposed screw heads | 35.6 mm | 2.1 g | 42 min |
| [03 Slim reach](slim.stl) | Recessed MarikoNode lid screws | 75.6 mm | 2.7 g | 48 min |

## Fit first

These are plastic fit prototypes. Motor torque, bit retention and fatigue have not been tested. A printed shank can shear off in the tool or release the bit. Keep the screwdriver unpowered for fitting. For powered work, use a rated metal holder that matches the screwdriver and bits.

1. Measure a bit that fits the electric screwdriver across opposite flats. These models suit a ¼-inch (6.35 mm) drive. Three matching shanks pressed flat to flat should measure 19.05 mm together. The plastic shank has no magnetic retention or locking groove.
2. Print with the male end on the bed, socket up. The project uses a 0.4 mm nozzle, 0.20 mm layers, an 8 mm brim and ten walls. All three sliced without sparse infill or supports. Remove the brim and check the seam and corners for burrs.
3. Check the sample by hand. Its 9 mm shank and 6 mm socket reproduce the friction lands. They should push in straight and release without tools. Stop if either end jams, splits or slips. The full adapters have an 18 mm shank, so check the available depth separately.
4. For the lid, check the slim nose with the bit seated before adding torque. It has a 6.3 mm diameter and a 47.2 mm straight section after the taper. The case CAD allows 6.6 mm, giving only 0.15 mm per side. Check printed parts for sag or seam ridges. The compact grip is too wide for these recesses.

## Adjustment and verification

Open [bit-adapter.scad](bit-adapter.scad) in OpenSCAD. Select the part, render and export STL. The main flats are 6.25 mm outside and 4.20 mm inside. Three shallow ribs on alternate flats take up clearance. For a tight fit, reduce the corresponding `drive_land` or `socket_land` in 0.02 mm steps and reprint the sample. These changes are radial. Adjust `drive_af` only to the measured drive size.

Run `python3 bit-adapter/check_fit.py` for the supplied dimensions. It checks the exported hexes, interference at the lands, insertion stops and access at all eight lid screw centres on the B14 and both B16 bases. The access check uses the bare case, a 28 mm bit and the modelled M3 socket heads. It excludes the actual screwdriver body and attached cables.

Run `python3 bit-adapter/build_h2s.py` after exporting all three STLs to regenerate and slice the project with the shared sensor tooling and Bambu Studio Flatpak.
