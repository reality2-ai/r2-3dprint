# B16E2 and A2 prototype shopping list

For the 17 December 2026 **Y31** assembly on PCB **e7ffabb7**. Quantities cover one
complete unit or both assembled main boards, each with one A2. The three
bare host boards and three spare assembled A2 boards get no harnesses.
Check the final assembly approval. This list assumes the submitted fit,
including the fixed Phoenix 1727010 screw terminal at J18, USB-C and
passive 8P8C jack. No loose solar connector is required at the board.
See [mechanical BOM](bom.md) for screws, seals and print quantities.
Links identify parts. Confirm availability, tax, pack sizes and freight
before ordering. An item marked trial needs a physical fit check.

## Loose parts for the bench

| Part and source | 1 unit | 2 units | Notes |
| --- | ---: | ---: | --- |
| [Voltaic W045](https://voltaicsystems.com/W045/) | 1 | 2 | Keep the P105 intact. 3.5 × 1.1 female to free leads, 560 mm nominal. Check jacket and weather protection. |
| [Voltaic P105](https://voltaicsystems.com/5-watt-panel-etfe/) | 1 | 2 | 5 W panel if needed. Use its factory lead with the W045. |
| [JST XHP-2](https://www.digikey.co.nz/en/products/detail/jst-sales-america-inc/XHP-2/555485) | 1 | 2 | J2 pack housing, XH 2.50 mm. Omit with a correctly terminated pack. |
| [JST ASXHSXH22K152](https://www.digikey.co.nz/en/products/detail/jst-sales-america-inc/ASXHSXH22K152/455-3240-ND/6684931) | 2 | 4 | 22 AWG, 152 mm pre-crimped leads for XHP-2. One per pole if making a harness. Mark positive. |
| [Vishay NTCLE101E3C90173](https://www.digikey.com/en/products/detail/vishay-beyschlag-draloric-bc-components/NTCLE101E3C90173/4896944) | 1 | 2 | Cell temperature probe, 10 kΩ, B25/85 3435 K. [RS NZ 179-3931](https://nz.rs-online.com/web/p/thermistor-ics/1793931) lists bags of 20. Check physical fit in holder. |
| [JST SHR-02V-S](https://www.digikey.co.nz/en/products/detail/jst-sales-america-inc/SHR-02V-S/759881) | 1 | 2 | J16 probe housing, SH 1.00 mm. |
| [JST ASSHSSH28K152](https://www.digikey.co.nz/en/products/detail/jst-sales-america-inc/ASSHSSH28K152/6009452) | 2 | 4 | 28 AWG, 152 mm pre-crimped probe leads, one per pole. Insulate and strain-relieve each joint. |
| Protected 1S3P pack with correct J2 lead | 1 | 2 | Specify a qualified 4.2 V charge pack and matching temperature harness. Confirm fit and protection before ordering. Avoid duplicating J2 and J16 components if supplied. |
| [DFRobot SEN0676](https://wiki.dfrobot.com/sen0676/docs/20081) with four leads | 1 | 2 | Reuse existing radar and harness. J6 accepts wires directly. No plug to order. |
| USB-C data cable | 1 | 1 | Shared, for direct J15 access on the bench. |
| [Round 1 m stranded copper Cat6 patch lead](https://www.pbtech.co.nz/product/CABCXT820100/Cruxtec-1m-Cat6-Ethernet-Cable---Black-Color) | 1 | 1 | Bench option. One straight-through cable can give two 0.5 m plug-ended tails. Measure OD, check plug and trim to fit. For sealed use see below. |

The JST pre-crimped jumpers have sockets at both ends. Allow one complete
lead per conductor to keep nearly the full length. Ask the pack supplier
for the finished pack and harness if possible. Verify J2 pin 1 positive,
pin 2 return. J16 pin 1 is temperature sense and pin 2 ground. The
engineering review still requires charge and thermal validation. Fit the
probe against the cells before charging. Keep the battery disconnected
while checking wiring.

With the front facing you and J18 at the top, J18 left is **pin 2 PV+**
and right is **pin 1 GND**. Check with a meter. Feed the free ends through
the gland. With power isolated, insert them into J18 from the antenna
edge and tighten the screws from above before seating the PCB. J6 top to bottom is sensor RX, sensor TX,
GND and switched 5 V. Check the actual sensor wire labels.

## Housing and radio samples

| Part and source | 1 unit | 2 units | Notes |
| --- | ---: | ---: | --- |
| [Amphenol LTW RCP-5SPFFP-SCU7B10](https://www.mouser.com/ProductDetail/Amphenol-LTW/RCP-5SPFFP-SCU7B10?qs=Wmhir8UuqEnPwWXNMKXL%252Bg%3D%3D) | 1 | 2 | Trial case socket. 100 mm internal plug lead to J10. Model uses about 98 mm. Test reach before buying a second. |
| [Amphenol RCP-00BMMS-SLM7001](https://amphenolltw.com/product-info/RJ/RJ.MiddleSize/RCP-00BMMS-SLM7001.html) | 1 | 2 | Trial cable shell. [DigiKey NZ](https://www.digikey.co.nz/en/products/detail/amphenol-ltw/RCP-00BMMS-SLM7001/7102730). Check mating plug and 5–6.5 mm jacket. One shell at case end only. |
| Round eight-core copper Cat5e or Cat6 cable plus compatible plain 8P8C plug | 1 set | 2 sets | Allow 0.5 m per pod for trial and trim. Model about 364 mm. Use 5–6.5 mm OD. Omit if the bench lead fits the shell and gland. No bulky snagless boot. |
| [Jaycar HP0720](https://www.jaycar.co.nz/3-6-5mm-dia-waterproof-cable-glands-pack-of-2/p/HP0720) | 1 pack | 2 packs | Two per pack. Trial one solar and one pod entry per unit. Confirm 3–6.5 mm single round jacket, actual thread, seat, seal, nut and keeper clearance first. |
| [Entaniya CA158-USBC-USBC-FM-100](https://e-products.entaniya.co.jp/en/list/cables-connectors/waterproof-cables-connectors/usb-type-c-cable-with-waterproof-connector-15-8/) | 1 | 2 | HOLD. Capped panel lead candidate. Only 15 mm axially at J15. Check upward elbow, CC and data both ways. Bypass on bench. |
| [GCT CAB654RF](https://gct.co/connector/cab654rf) pigtail with O-ring | 2 | 4 | Trial U.FL to reverse-polarity SMA bulkhead. One per radio. Confirm length, hex seat, centre contact and module connector before buying. Allow for the Wi-Fi bend at L4. |
| [TE ANT-915-IPW1-RPS](https://www.digikey.co.nz/en/products/detail/te-connectivity-linx/ANT-915-IPW1-RPS/15293389) | 1 | 2 | LoRa trial for a 902–930 MHz deployment only. Verify network band, permitted gain and clearance. |
| [Quectel YEBT001W1AM](https://www.digikey.co.nz/en/products/detail/quectel/YEBT001W1AM/26236141) | 1 | 2 | 2.4 GHz Wi-Fi trial. Confirm mounting and RP-SMA mating. |
| Insulation, cable ties, cushioned strain relief and protection for inline solar joint | 1 set | 2 sets | Keep cable loads off the connectors. Fit a drip loop and test seals on an empty case. |

J10 is a dedicated sensor port. **Never connect Ethernet or PoE.** On the
bench plug a passive lead directly into J10. For the bridge version plug
the panel tail into J10 before seating the PCB. At the pod end thread the
free wires through the gland, bottom cap and seal before soldering to A2 J1. Check
the entire unpowered chain pin for pin. J10 pins 1–8 to A2 J1 pins 1–8
carry SCK, GND, ADXL355 CS, MOSI, LIS2DW12 CS, MISO, WAKE_N and POD_3V3.
No second panel jack or E1 adapter. The illustrated W045 inline connection
needs separate protection. Never clamp two loose conductors in a round seal.

## Optional expansion only

J7 takes a [PHR-2](https://www.digikey.co.nz/en/products/detail/jst-sales-america-inc/PHR-2/608607)
with a normally open dry contact. J9 takes a four-way JST SH lead for
3.3 V I²C. J17 takes a [GHR-04V-S](https://www.digikey.co.nz/en/products/detail/jst-sales-america-inc/GHR-04V-S/807816)
with GH contacts for the board-specific 3.3 V RS-485 interface. J13 and
J14 use 2.54 mm female leads for GPIO and service UART. None of these
harnesses is required for the basic radar and A2 build.
