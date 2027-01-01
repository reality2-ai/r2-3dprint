# Dovetail fit comparison

The original zero-clearance fit bound and a case split during hammering.
The subsequent 0.25 mm vertical / 0.15 mm back-relief coupon was reported
a little too loose. The user subsequently reported **number 2 fits easiest**.
Its 0.15 mm vertical / 0.05 mm back relief has been adopted for the full
uprights. Sockets are unchanged. [Selection record](selection.json)

[H2S ASA comparison plate and STLs](../../../sensor/dovetail-fit/)

Reuse the cleaned socket from the previous combined test. The plate prints
two feet with raised bars on their grips, away from the mating faces.

| Foot | Upper/lower clearance, each side | Nominal back gap |
|---|---:|---:|
| Previous loose test | 0.25 mm | 0.35 mm |
| **1 bar** — comparison | 0.20 mm | 0.25 mm |
| **2 bars** — selected | 0.15 mm | 0.25 mm |

Both candidates use 0.05 mm back relief. At the production 0.20 mm layer
height, the previous coupon's back ended at printed Z16.8; both candidates
restore the Z17.0 layer. The [validation](validation.json) checks the actual
toolpaths as well as nominal CAD. Small changes to this horizontal face can
change a whole printed layer, so nominal gaps alone do not predict fit.

Cool the prints and trim their brims. Clear the socket membrane and remnants.
Foot 2 is the selected fit. For further comparison, prefer a fit that seats
fully with firm hand pressure and little rocking. Stop if it binds; do not
hammer. Sliding backwards out of the open end is expected on a single
socket: the full assembly's opposed sockets, cradle and pins provide retention.
Compare both feet in the same socket. A coupon does not establish two-foot
spacing, full-case distortion or wind strength.

Build from the repository root with the sensor CAD Python environment,
Bambu Studio and its installed profiles:

```sh
python3 parts/working/dovetail-fit/build.py --work /tmp/mariko-dovetail-comparison
```

The script temporarily changes the imported male parameters while generating
each coupon, then restores them. It does not modify current CAD or regenerate
the full uprights. Both insertion and capture are checked against the current
cleaned socket. The printing orientations match the production parts.

The original [validation](validation.json) records the comparison build before
selection; its production-status wording and source hashes refer to that build.
