# Proposed variant — fixed vibration pod for MarikoNode 73

The vibration pod stays bolted flat to the steel bridge plate when the
[MarikoNode 73](compact.md) lifts off. Both accelerometers keep the same
mounting position while the main unit is serviced. The [clamps](vibration.md)
stay in place. The captive cable disconnects at the service end of
the main case. Keep both centre anchor holes free.

## 3D proposal

[A2 on the bracket](view/MarikoNode-73.html#Mount) ·
[Bridge link](view/MarikoNode-73.html#Pod) ·
[Connector close-ups](view/MarikoNode-73.html#Connectors) ·
[Capped USB-C](view/MarikoNode-73.html#USBC) ·
[Open pod](view/MarikoNode-73.html#PodOpen) ·
[Accelerometers](view/MarikoNode-73.html#Sensors) ·
[Removal](view/MarikoNode-73.html#Disconnect)

The model uses the R2-Vibration-A2 KiCad layout, including mounting
holes, front traces and the eight cable pads. Component shapes are
approximate. Use **Open pod** to inspect the wiring and **Removal** to
see the main case lift clear. The cable stays on the steel plate with
the pod. **Sensor wiring only. Never connect Ethernet or PoE.**

The [73 mm R16 case](r16.md) has the same side sockets in the full
assembly and bridge views. The opposite end carries only the two antennas.
The [PG7 gland](view/MarikoNode-73.html#SolarGland) fits the solar floor opening in the model.

## B16E1 connector review

The USB-C enclosure fitting and main sensor socket remain candidates.

For one Voltaic P105 or P110, keep the factory plug and W045 connection
outside. Pass the free ends of the W045 through the existing solar gland.
Seal on the intact jacket and secure the lead inside. No separate solar
bulkhead is planned. On B16E1, use the existing **J18** terminal.
Pin 1 is GND and pin 2 is PV_RAW (positive).
**Never connect the Voltaic panel to J1.** J1 is for the original 5 V
lid only. See the
[B16E1 solar connection notes](compact.md#b16e1-external-solar-connection).

## Proposed main board for the printed case

[Lift the board](view/MarikoNode-73.html#R16) ·
[J10 underside](view/MarikoNode-73.html#J10) ·
[J15 USB-C relief](view/MarikoNode-73.html#J15) ·
[Compare with B16E1](view/MarikoNode-73.html#R16Outline) ·
[Inspect the corner gap](view/MarikoNode-73.html#R16Gap) ·
[J18 screws](view/MarikoNode-73.html#J18) ·
[Cable route](view/MarikoNode-73.html#PVRoute)

The viewer uses the B16E2 KiCad layout with simplified package bodies on
both faces. The source is `MEG Radar Sensor/ESP32/b16e2/build/MarikoNode.kicad_pcb`
in r2-pcbs. The snapshot in `scripts/preview/b16e2.json` records the board
and Y31 assembly BOM hashes. The BOM sets the fixed J18 geometry. Board fit shows the empty service seats. Bridge link shows the fitted sockets.

- Seat the lead in rear J10 before lowering the board. It faces +X and
  extends 11.45 mm below the seat. The trial panel socket centre is
  (−18.5, −78.5, 18.5) mm in case coordinates. Check that the boot can turn here.
- J15 opens towards increasing PCB Y. Its left edge relief is 12.65 mm
  deep with R1 internal corners and only 15 mm axial clearance. Test a
  compact upward right-angle plug. The viewer omits the USB-C tail
  because a straight Entaniya plug has no confirmed fit.
- J9 and J17 are vertical. The antenna ports retain their locations.
  The straight Wi-Fi lead interfered with L4, so the preview shows a
  trial 2.4 mm coax turning upwards. Verify the actual bend and boot.

The B16E2 e7ffabb7 preview uses a trial PG7 gland at X +15, Y +57.
The intact P105 plug mates to W045 outside the housing. The stripped
W045 leads enter the fixed Phoenix 1727010 at J18 from the antenna edge.
Tighten both screws from above before seating the PCB.
Remove both antenna fittings for board travel.

The new outline can depart from the RAK case shape while retaining the
existing four posts. The candidate is an **87 × 137 mm rounded rectangle
with 16 mm corner radii**. The post pattern is 75 × 97 mm, at X = ±37.5 mm
and Y = ±48.5 mm from the board centre. The DXF marks centres only.

The straight insertion check projects the empty [compact base](stl/compact/r16/base.stl)
above Z = 40.701 mm, just above the PCB seats. The R16 bare outline
has **0.974 mm minimum nominal clearance**. R8 and R12 both interfere.
The R16 shell check gives **0.785 mm** at J4 for the
populated shell check. This excludes the lid, bulkheads, nuts and wiring.
Before adopting the outline, check printed tolerances, components on
both faces, screw and tool access, the pack, antenna leads and the J18
harness throughout insertion and removal.

The companion files in the sibling PCB repository are
`r2-pcbs/Bridge Vibration/PORTS.md`, `concept/R16-envelope.dxf` and
`concept/clearance.json` under the same directory. The outline is for
review only. The B16E1 and RAK designs remain unchanged.

## Pod fasteners

The [ASA pod](view/MarikoNode-73.html#SlidePod) slides over the board
from above. See [assembly and seal checks](a2-slide.md) for the lower
cap, two edge keys, locating bumps and gasket. Use six M3 × 10 screws.
Two secure the recessed cap. Four hold the 3.2 mm lugs to the plate.
The PCB sits on the integral rails without screws or spacers.

Looking at the 208 × 72 × 8 mm plate from the case side, measure from
the lower left. Use all four combinations of U88,119 and V16,67 mm.
Drill Ø2.5 in steel and tap M3 × 0.5 through. The printed bench plates
have Ø2.65 pilots. Keep both U104 mounting holes clear of anchor heads.

Feed the captive cable through the PG7, cap and seal before soldering.
Verify pin order against A2 J1. Allow room to slide the loosened cap
back along the cable for service. Check strain relief and water sealing.

## Main case connector

Fit the internal panel lead to the underside J10 jack before seating
the board. The preview uses one of each proposed part below. The pod
end has no jack or internal patch lead.

| Part | Proposed interface |
| --- | --- |
| [RCP-5SPFFP-SCU7B10](https://amphenolltw.com/product-info/RJ/RJ.MiddleSize/RCP-5SPFFP-SCU7B10.html) | Front-fastened panel receptacle with a nominal 100 mm internal RJ45 plug lead. IP67 unmated. |
| [RCP-00BMMS-SLM7001](https://amphenolltw.com/product-info/RJ/RJ.MiddleSize/RCP-00BMMS-SLM7001.html) | Threaded feed-through shell at the case end. IP67 mated with a round Ø5.0–6.5 mm cable jacket. |

The 100 mm lead reduces nominal internal length by about **205 mm in the main case** compared with the [305 mm RJ45-ECS option](https://www.gowifi.co.nz/specs/RJ45-ECS.pdf#page=3).
Use the [Amphenol LTW panel drawing, revision D](https://www.micro-semiconductor.fr/datasheet/1d-RCP-5SPFFP-SCU7B10.pdf#page=1)
for preliminary sizing. Recheck the current drawing, STEP model and
samples before fixing dimensions. IP ratings apply to the components.

| Feature | Preliminary allowance in the main case |
| --- | --- |
| D-shaped cutout, viewed from the rear | Ø20.8 ± 0.1 mm, flat to opposite edge 19.4 ± 0.1 mm. Requires a dedicated seat separate from the PG7 entries. |
| Maximum panel thickness | 4.2 mm without cap, 3.0 mm with waterproof or dust cap. Check the flat sealing surface and nut access. |
| Socket body | 37.6 ± 0.45 mm from the front of the thread to the rear cable exit. Determine the inside projection from the seated gasket plane. |
| Cable length L | 100 ± 10 mm from the rear cable exit to the back of the internal plug. Allow separately for the plug body and latch. |

Check reach and service movement with a 90 mm tail, then check storage
and pinching with a 110 mm tail. Only the length left after routing
between the two connectors is available for the service loop.

The main case route measures approximately 97.8 mm against a nominal
100 mm lead. Check the plug boot and PCB-side latch, then verify that
there is enough slack for assembly without pulling on J10. Keep the
lead off the radar, screw posts and gasket.

## Mounting checks and removal

- Fit the pod with the case and keeper removed. The preview checks a
  Ø10 driver envelope at all four lug positions. Confirm access with the
  intended driver and check edge distances before drilling.
- Check actual weld beads, seating and anchor hardware. Ten positions
  clear the nominal Ø18 × 8 head envelopes. The centre two are reserved.
  The placement study does not specify bridge anchoring or load capacity.
- Check the seal and gland with the keeper installed. The model checks
  the Ø6.5 shaft path, both clamp positions and the slim spanner sweep.
  Allow for printing tolerances and movement of the real cable.
- Support the case. Disconnect the external plug **at the case** and
  keep it clear of the lift. Remove the lock and keeper, release the
  clamps, then lift the case. The cable and A2 stay on the plate.
  Repeat on the bench and check hand clearance, the cable bend and
  vibration transfer before considering a field installation.
