# MarikoNode 73 mm · B14 base and retrofit options

## New B14 print

In OpenSCAD choose `mounted-b14` for the assembled preview or `base-b14` for the shell.

Print **base-b14.3mf** (H2S ASA) or **base-b14.stl** and the shared lid.
Keep USB-C, LoRa and the underside solar gland. The other three floor
pads stay closed. B14 uses its onboard Wi-Fi antenna and accelerometers,
so the wall is continuous at both the Wi-Fi and RJ45 positions.
No blanks or sealant joints are needed there. Check the fitted ports and
lid for leaks on an empty enclosure before installing electronics.

Choose **B14** at the top of the [73 mm viewer](view/MarikoNode-73.html#B14Case).
[Board & ports → Ports](view/MarikoNode-73.html#B14USB) shows the solid
wall beside the USB-C socket. **LoRa only** shows the opposite end.
**USB-C** shows the socket open or capped. See [B14 wiring](#b14-wiring)
for the separate USB harness. The GLB export follows the selected assembly.

The B14 preview uses the submitted KiCad outline and component positions.
Package shapes are approximate and the internal harness is omitted.
Plate 03 includes the [two-cell holder](print/h2s/plates/B14-two-cell-holder.3mf).
The viewer shows a trial base centre at X −6.7 mm, Y −26.7 mm relative to
the case centre, long axis along Y, with 2 mm allowed for mounting material
above the PCB. Check actual terminal blocks, plugs, wiring and lid clearance
before fixing it. The three-cell B16E2 holder overlaps J6 on B14.

## Retrofitting a B16 shell

If you already have either B16 shell, bond the two blanks from outside.
Keep LoRa and USB-C open. No drilling is needed.

In the [73 mm viewer](view/MarikoNode-73.html#B14), select **Board & ports → Retrofit blanks**.
Select **Wi-Fi blank** to see the antenna end, or open the [installed blank beside LoRa](view/MarikoNode-73.html#B14WiFi). Compare the
blanks, adapter and trial M8 fitting. **Exploded** shows the nut behind the
wall. **Grooves** shows the sealant path in red. Hide it in **Parts** to
inspect the recesses. The M8 model is illustrative. Do not use the pin
positions as a wiring diagram.

### Blanks for an existing shell with USB-C

Open **b14-usbc-blanks.3mf** on the H2S. Print one **b14-wifi-blank.stl**
and one **b14-rj45-blank.stl**. The existing Ø15.85 mm D-shaped opening
takes the USB-C fitting directly. Check its nut, cap and panel seal.
No USB insert is needed.

For a different service fitting, **b14-inserts.3mf** includes the same
two blanks and both optional inserts. Use **b14-usb-m8.stl** for the
RAK fitting or **b14-usb-blank.stl** to close the port entirely.

Print the broad
outside faces on the bed. The ASA trial uses a 0.4 mm nozzle, 0.20 mm
layers and no supports. The two stepped bridges in the M8 pocket are
intentional. Check the bore and seat for first-layer spread.

## Wi-Fi blank

Face the antenna end from outside with the lid up. The **right-hand**
seat, closer to the centre lid screw, takes the blank. Leave the left-hand
seat for LoRa. The two hex pockets are identical, so check before bonding.
For a fit trial use the RP-SMA sample on the fit plate.

Print with the broad face down. Dry-fit the 6 mm stem and hex shoulder
from outside. The shoulder seats on the flat surface around the bore.
The flange clears the raised rim by 0.2 mm by design. Apply a continuous
bead of ASA-compatible adhesive sealant in the 1.2 mm wide, 0.4 mm deep
ring on the shoulder. Align the hex, seat and retain until cured. Leak-test
the empty case. A watertight STL describes a closed mesh only.

## Service end fit and seal

1. Dry-fit on the service-end sample or empty case. The flats face each
   other. Each insert allows 0.25 mm clearance per side. Both flanges
   should sit flush without force.
2. For M8, trial-fit the complete connector, gasket, nut, cap and mating
   cable before bonding. The Ø8.4 mm bore and 1 mm deep hex recess suit
   the trial RAK dimensions of 11 mm across corners plus 0.30 mm clearance
   per flat. The recess measures 10.13 mm across flats. Allow 3.4 mm from
   the hex seat to the nut face, plus the hardware's seals and washers.
   Check thread engagement and seating. Other M8 connectors can use a
   different panel thread, flange and key.
3. Clean and prepare the mating surfaces as directed by the adhesive
   manufacturer. Use a sealant that bonds to ASA and can retain the
   insert. Apply a continuous bead in the 1.6 × 0.4 mm groove under each
   flange **before** pressing it home. Hold in place through the full cure.
   The D flat prevents rotation. The adhesive retains the insert axially.
4. Seal the M8 connector separately with its own panel seal. Keep threads
   and contacts clean. Support the fitting when tightening or unplugging.
   Check retention and leak-test the empty case before installing the PCB.
   These parts have only been checked in CAD and the slicer. There is no
   tested ingress rating.

## B14 wiring

The USB-C service socket needs a B14-specific USB 2.0 harness. The
[Entaniya CA158 extension](https://e-products.entaniya.co.jp/en/list/cables-connectors/waterproof-cables-connectors/usb-type-c-cable-with-waterproof-connector-15-8/)
ends in a USB-C plug inside the case. B14 has separate power and data
connections. Verify the mating adapter supports USB data and implements
the [USB-C sink configuration](https://www.ti.com/lit/an/sdaa284/sdaa284.pdf)
before use. The viewer shows the external fitting only.

These are numbered pads from the B14 ECO board at revision `73a8538`.

| Header | Pin 1 | Pin 2 | Pin 3 |
| --- | --- | --- | --- |
| J12, JST ZH ZHR-2 | GND | VBUS +5 V | — |
| J15, screw terminals | USB D− | Wake, leave open for USB | USB D+ |

B12 reverses the J12 power pair. The later B16 terminal numbering differs
from B14. Check each contact by continuity with power disconnected.
Confirm 5 V operation and data in both plug orientations on the bench.

## Rebuild

From `sensor/`, run `python scripts/b14_inserts.py --slice` with the
sensor build environment and Bambu Studio Flatpak. Use `--check-only` to
check the existing STLs against both bases and the two port samples. In
`src/sensor_box.scad`, preview `part="b14-m8"` or `part="b14-blanks"`.
