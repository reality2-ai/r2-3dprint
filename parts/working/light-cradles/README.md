# Low solar cradles · H2S bench trial

[Earlier H2S trial project](earlier/Low-cradles-H2S.3mf) · [Compare cradles offline](Cradles.html) · [P105 image](P105.png) · [FIT0600 image](FIT0600.png)

Choose **Side** and switch between **Current** and **−12 mm** to see the latest change. The viewer includes stills for computers without WebGL. Use `Cradles.html?side#images` to go straight to those side views.

For printing open [MarikoNode-H2S.3mf](../../../sensor/MarikoNode-H2S.3mf) as a project. **Use plate 4 for clips and pins, then plate 11 for P105 or 12 for FIT0600.** Both use the same new short rear stop. Existing uprights and long pins fit. The [earlier projects](earlier/) are comparison inputs and superseded print layouts.

| H2S plate | Parts | Estimated time | ASA |
|---|---|---|---|
| 4 | 8 lid clips, antenna brace, cable guide, 2 pins and stop | 1 h 54 min | 28.6 g |
| 11 | P105 cradle | 3 h 12 min | 60.4 g |
| 12 | FIT0600 cradle | 3 h 45 min | 71.2 g |

The historical estimates include the pins and stop. Current estimates separate the clips plate. Preserve the textured PEI, 0.4 mm nozzle, 0.20 mm ASA profile and 8 mm outer brim on the cradles. The clips plate has a separate 10 mm brim around each part. Supports are off. The curved lips use 0.08 mm layers from Z27 to 32.6 mm for P105 and Z28.6 to 34.2 mm for FIT0600.

## Fit and limits

The panel seats move perpendicular to the panel. The P105 drops 15 mm, leaving 3.4 mm above the central fork arch. The FIT0600 drops 13.4 mm, leaving 2.55 mm between the arch and the eyelet channel. These thicknesses are design allowances. The open frames retain a continuous lower spine with three curved retaining sections per side for the P105 and four for the FIT0600.

Check the cooled print for curling, roof sag and blocked pin slots. Follow the [assembly sequence](../../current/sensor/tree-solar/#assemble-away-from-the-bridge). Leave the short stop out until the panel is in place. Slide slowly and check the P105 cable junction over the rear post (1 mm nominal clearance) or both rows of FIT0600 eyelets. Make sure the short stop springs open and can be released. Check for panel flex, twist and corner lift under controlled bench load.

CAD checks use rigid part envelopes and prescribed movement. Fit, spring force, durability and wind performance still require physical tests. See the [load notes](../../current/sensor/tree-solar/loads.md).

## Rebuild

Follow the [solar CAD rebuild instructions](../../current/sensor/tree-solar/#rebuild) for printing and checking the current geometry. Run `python compare.py` here to bundle the viewer and 32 stills, with Three.js on NODE_PATH, esbuild on PATH and CHROME pointing to a Chromium headless shell. Update the estimates here and in compare.js after geometry changes.
