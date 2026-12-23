# MarikoNode 73 mm mechanical bill of materials

> The bolted enclosure and its solar frame are archived. For clipped B14 and B16 builds, use the [current plate guide](../../../).

See [the order checklist](fittings.md) for loose connectors and leads. Use r16.md for B16E2 assembly checks. Count one steel bracket per new mounting location. A Mariko case and a RAK cage can take turns on the same bracket.

| Build | Required prints | M3 × 10 | M3 × 16 |
| --- | ---: | ---: | ---: |
| Mariko case with PCB, without solar | 2 | 12 | 0 |
| P105 mount alone | 8 | 0 | 10 |
| Mariko case with PCB and P105, combined | 10 | 12 | 10 |
| A3 bench pod alone | 2 | 0 | 4 |
| Mariko case, P105 and A3 bench pod, combined | 12 | 12 | 14 |
| Cage for an existing RAK solar box | 1 | 0 | 8 |

These are fitted quantities, excluding spares, test pieces, logo and battery holder or joiners. Plate 03 adds two holder parts and two flat joiners (one spare) for a total of 14 pieces on either board across all three plates. Use M3 × 0.5 socket head cap screws, measured under the head. The model allows for Ø5.5 × 3 mm heads and a 2.5 mm hex key. No separate M3 nuts or washers are counted. Keep the longer screws away from the main lid.

## Print list

Choose one base and one lid. Project names below are for H2S ASA. See the [STL checklist](stl/) for raw meshes. For B14 omit the external Wi-Fi, A3 pod and RJ45 hardware and use the [B14 USB harness](b14-inserts.md#b14-wiring).

| Assembly | Print file stem | Qty | Selection |
| --- | --- | ---: | --- |
| B14 | base-b14 | 1 | USB-C and LoRa. Solar entry open, three solid pads. No blanks |
| B16E2 | compact | 1 | One solar entry, three solid pads, USB-C, A3 sensor, LoRa and Wi-Fi |
| Mariko | compact-lid-outline, compact-lid or compact-lid-two-colour | 1 | Face down. Choose the single-colour outline, insert recess or flush two-colour tree |
| A3 trial | a3-shell, a3-floor | 1 each | Print separately from the bolted case |
| P105 | compact-shoe | 2 | Two recessed head seats per shoe. Rotate the second shoe 180° |
| P105 | compact-carrier | 1 | Keep the lock sockets smooth |
| P105 | compact-beam | 2 | Matching 25° pair. Substitute two compact-beam-15 or two compact-beam-45 for another tilt |
| P105 | compact-p105-frame | 1 | Check for M3x16 underneath |
| P105 | compact-p105-rail | 2 | Rotate the second rail 180° |
| RAK | rak-cage | 1 | Use the M3x16 marking and 10 mm webs |

For four open entries use **compact-four**. Print just one base. Try **compact-port-test** and **compact-gland-test** first.

The **logo-inlay** is optional. Each [H2S set](print/h2s/plates/) includes one clip base and one contact frame for 69 mm protected cells (B14 two-cell, B16 three-cell), plus two **gasket-joiners**. Use one per silicone tube loop. Supply the copper strips separately. The larger holder fouls B14 J6.

## Screw allocation

| Size | Qty | Where it goes |
| --- | ---: | --- |
| M3 × 10 | 8 | Up through the base flange into the blind lid pilots. Longer screws can pierce the lid |
| M3 × 10 | 4 | PCB to standoffs. Allow 8.4 mm into a 10 mm pilot with a 1.6 mm board. Check component and head clearance |
| M3 × 16 | 2 | Lower shoe locks into case ends |
| M3 × 16 | 2 | Upper shoe locks into smooth carrier sockets |
| M3 × 16 | 2 | Low spacer feet into smooth carrier sockets |
| M3 × 16 | 2 | Recessed frame screws into spacer tops |
| M3 × 16 | 2 | Rail stops into tapped frame sides |
| M3 × 16 | 4 | A3 sleeve to tapped plate |
| #4-40 | 2 | Trial A3 jack fixings. Confirm gasket, engagement and length before ordering |
| M3 × 16 | 8 | RAK cage only, from below into factory inserts. Check the nominal 3.4 mm thread engagement on the actual box |

For the main case and solar mount, tap the Ø2.65 mm printed pilots M3 × 0.5, respecting the blind depths. Leave clearance bores, slots and carrier sockets smooth. Check that each screw seats without bottoming. Trial pieces can reuse these screws.

## Fittings per Mariko case

| Qty | Part | Fit check |
| ---: | --- | --- |
| 1 | Hollow silicone seal, 4 mm OD, 2 mm ID | 453.1 mm nominal finished loop. Allow extra stock for trimming and joining |
| 1–4 | [Jaycar HP0720](https://www.jaycar.co.nz/3-6-5mm-dia-waterproof-cable-glands-pack-of-2/p/HP0720) with sealing washer and locknut | One for solar and up to three spare cables if the gland fits. One per 3–6.5 mm round cable. Two per pack. Check the test strip first. Seal any unused opening with a blanking plug |
| 1 | Intact DFRobot SEN0676 | Check the threaded neck and Ø49 mm seat |
| 1 | Radar face gasket | Model assumes 49 mm ID, 52 mm OD, 1 mm compressed |
| 1 | G1½ retaining nut | Model assumes 8 mm thickness. Check supplied hardware before ordering |
| 1 | Capped USB-C panel fitting | ePartners GA8005-1 · Ø11.4 mm round hole · verify PH lead adaptation for the board |
| 1 | Amphenol LTW RCP-5SPFFP-SCU7B10 | Sensor socket with lead to J10. Use a sealed blank if omitted |
| 1 | RCP-00BMMS-SLM7001 | Mating shell on B16 end of detachable A3 lead for sensor builds only |
| 1 fitted | Phoenix Contact 1727010 | Y31 fixed screw terminal at J18. No loose plug to order |
| 1 | LoRa antenna set | Include bulkhead, seal, nut and pigtail |
| 1 | Wi-Fi antenna set | Dual-antenna bases only. Include bulkhead, seal, nut and pigtail |
| 1 | Voltaic P105 5 W with lead | Only for a P105 build. Route the bare-ended cable through PG7 to J18. Check reach at the selected tilt before trimming |

The electronics, cells, contacts, tape and internal wiring depend on the board build. The RAK option reuses the complete Unify 150 × 100 × 45 mm solar box and its existing radar seal.

## Steel bridge mount per location

[Three-sheet A4 drawing](fabrication/MarikoNode-73-bracket.pdf) · [Drawing and DXF downloads](view/MarikoNode-73.html#Drawing) · [Split pin](view/MarikoNode-73.html#SplitPin) · [Padlock](view/MarikoNode-73.html#Padlock)

The two 1:1 mm DXFs cover the welded steel plate and pressure strip. Make two strips. See sheet 3 for the locking bar. Leave the central anchor pair unused with the A3 pod.

| Qty | Item | Fabrication reference or dimensions |
| ---: | --- | --- |
| 1 | Steel backplate | 210 × 70 × 8 mm, welded-plate.dxf. Leave the four weld centres solid. Drill the four Ø2.5 A3 holes and tap M3 × 0.5 |
| 4 | Fully threaded M10 × 1.5 × 40 hex bolts | 16 mm across flats, 6.4 mm head. Weld the threaded ends to the plate |
| 2 | Steel pressure strips | 30 × 60 × 3 mm, two Ø11 holes each, pressure-strip.dxf |
| 4 | M10 × 1.5 thin nuts | 16 mm across flats, 5 mm thick. No washers in this trial |
| 1 | 316 stainless keeper pin | Ø6 × 150 mm under Ø12 × 4 head. Ø3.5 cross-hole 7 mm from tip, keeper-pin.svg |
| 1 | Padlock or split pin | Choose a Ø3 mm shackle (ABUS 165/20 envelope) or a 3.2 × 16 mm 316 stainless split pin |
| Site-specific | Bridge anchors and any associated washers or nuts | The 12 Ø8.6 holes are alternatives. Confirm the substrate, pattern, anchor type and quantity before ordering |

Both options use the same Ø3.5 mm cross-hole in the long keeper. Only the padlock deters removal. For an unlocked installation, trial a [316 split pin, SPIA4M32X16](https://www.hardiefasteners.co.nz/pdfs/Stainless%20Steel%20Fasteners%20and%20Marine%20Hardware%202021.pdf#page=110). Check the fit and vibration response with the legs spread. Allow a fresh pin for every refit beyond the initial quantity.

**Fit both strips and all four nuts before welding.** From the bridge outwards the stack is plate, nut, strip, printed track lips, bolt head. Check welded-bracket.svg with the fabricator for head orientation, travel, weldability, corrosion protection and nut retention. Field loads, vibration response and sealing still need physical tests.

## A3 bench fit

Use the [A3 instructions](a3.md) for the trial floor, socket and seals. The totals above cover the M3 screws only.

## Printed bracket for bench fitting only

**bracket-16.3mf** has 16 parts for H2S. **kit.3mf** has 18 parts for
A1 mini. Both use two **clamp-plate**, four **stud**, eight **nut** and one
**pin**. Add one **plate** for H2S or one **centre** and two **end** for
A1 mini. Seat one nut against the plate and use the other for the clamp
on each bolt. For an existing screw-in kit, print four extra **nut**
copies. Print the A3 parts separately. See
[the fit test](bracket-fit.md). Use metal hardware for the field mount.
