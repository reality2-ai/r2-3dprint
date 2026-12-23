# Drop-in solar cradle · original bench trial

[Open the two-plate H2S project](Drop-in-solar-H2S.3mf) in Bambu Studio as a project. Plate **1** is the Voltaic P105 and plate **2** is the DFRobot FIT0600. Print only the matching cradle. Use the saved ASA, textured PEI, 0.4 mm nozzle, 8 mm brim and fine layer settings. Supports are off.

Keep the two long pins that attach the cradle to the uprights. Omit the **short vertical panel stop**. The original far end remains closed. At the bridge end the two fixed stops are 2.2 mm high, with a 48 mm gap for the junction box and lead. Both faces of each stop have the same small edge break.

## Bench check

1. Check the cooled part for bowing and clean up the channels. Use a sacrificial sheet matching the panel and its fittings first. The available flex and acceptable bending of the actual laminate are unverified.
2. With the cradle off the mount, feed the lead through the middle. Bow the sheet across its width with its centre up, keeping both long edges in the grooves. Slide it from the bridge end towards the far stops. Let it settle flat behind both entrance stops. Stop if the sheet binds or requires force.
3. Confirm both stops engage. Check straight withdrawal, corner lifting and twisting over a bench. Reverse the bow and slide back through the same opening to service the panel. Compare release in both directions and inspect the stops and panel edges for damage.

The CAD trial imposed a circular bow with the long edges following the rails. A centred 2.5 mm rise still met both stops. A 3 mm rise cleared them by about 0.2 mm in the nominal models, including the P105 junction and assumed FIT0600 eyelet envelopes. Actual thickness, cable routing, printing tolerances and local twisting can change this result. The model does not predict release force, allowable panel strain, tamper resistance or wind capacity. Keep the pinned production projects unchanged pending original bench trials.

Run `python trial.py` with the [solar build tools](../../current/sensor/tree-solar/#rebuild) to check and slice a new pair from the current CAD. Use a separate working copy to preserve the original trial.
