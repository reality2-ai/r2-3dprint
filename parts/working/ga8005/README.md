# GA8005-1 USB-C fit trial for printed B14 and B16 shells

Earlier trial only. For the measured 11 mm thread use [the current plate](../../current/sensor/keyed/upgrades/#usb-c-retrofit).

[Open this H2S project](GA8005-fit-H2S.3mf) as a project. The [ePartners listing](https://epartners.co.nz/products/usb-socket-with-lead-type-c-waterproof) gives a 14 mm body length. The thread diameter and recommended mounting hole are unknown. These sizes are trial bores in mm.

Viewed from the front of the bed, the five columns run **10.4, 10.9, 11.4, 11.9, 12.4** from left to right. Each contains the stepped outer insert at the front and its matching round washer behind. The object names include the bore sizes. Keep pairs together when removing them. The H2S ASA estimate for all five pairs is 5.8 g and 47 min.

1. Remove the socket nut. Check the PH plug passes through both pieces. Choose the smallest bore that lets the threaded body slide through freely. Check the flange and tether sit flat with enough overlap. Stop if none fits.
2. Face the stepped insert into the existing D opening from outside. Its flat points towards the centre of the case. Keep the sealing groove against the outer wall. Put the washer inside under the nut. The case and both printed flanges use 5.5 mm of thread length before any rubber seal or tether. Check the nut engages fully and bears on the washer.
3. Dry-fit before applying sealant. Check both the insert-to-case joint and the socket-to-insert joint. Test the empty enclosure for leaks before installing electronics. No ingress rating has been established.

Report the successful bore, actual thread diameter over the crests, flat if present, and front flange diameter before changing the main shell. The socket's 4-pin PH lead requires a compatible pinout. The existing CA158 USB-C tail is a different connector.

Run `python trial.py` with the sensor CAD dependencies, OpenSCAD and Bambu Studio Flatpak to rebuild the test plate. The script checks the fit against the five earlier housing meshes from 2835686 and runs a local slice.
