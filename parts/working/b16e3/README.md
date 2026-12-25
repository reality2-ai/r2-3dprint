# B16E3 three-cell probe fit study

Concept only, against B16E3 board revision `e4906b9f`. Use the sensor CAD Python environment and run `python fit.py` with OpenSCAD available. The script builds both solids in a temporary folder. It reads the sibling r2-pcbs checkout and leaves all production geometry, print projects and board files alone.

Coordinates are KiCad X and Y in mm with Z above the PCB component face. The E3 front placements match the E2 reference envelopes with the U42 and height corrections used in the PCB team's fit review. The check covers 278 front placements, a clipped B16 shell and outline lid. It excludes lead dressing outside the trial corridors, solder fillets, the back of the PCB, deformation, assembly force and thermal performance.

## Geometry and assembly

- The 64 × 60 tray occupies X 11.50–75.50 and Y 55.70–115.70. Six trial insulating supports are 6 × 8 × 2.3, starting at X 18, 39 and 62 and Y 60 and 103. Confirm actual landing areas including exposed test points and vias before bonding.
- Three Ø18.5 × 69 cylinders sit at X 22.25, 42.25 and 64.75, Y 85.70, Z 14.75. Their tops reach Z 24.0. The nominal lid underside is Z 27.5. The end contact preload is intentional and excluded from the cell check. Recheck contact pressure, latching and polarity on a dummy assembly.
- Keep the [Vishay NTCLE101E3C90173](https://wwwlegacy.vishay.com/docs/29152/ntcle101e3c9017x.pdf) centred at X 53.50 Y 85.70, leads along Y at 2.54 pitch. Lower the empty tray straight over it. The 5 × 8 slot passes through both tray and roof. The screen includes a 0.5 allowance around the 2.8 × 3.5 envelope during insertion. The trial body centre at the cell axis and top at Z 18.75 assume an 8 mm body. Confirm the installed profile with the assembler.
- Both holder latches move to Y 70.70. The J2 side opening reaches X 13.25 over Y 77.50–86.50. The U12 relief covers X 73.50–75.50 over Y 79.70–86.70, raising the underside to Z 3.80 over the near pads that start at X 74.30.

## Open fit issues

**J2 must be connected before fitting the upper contact frame.** The [JST XH family drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) gives 9.8 mm assembled height. The trial plug extends to X 12.75 and Z 10.40, leaving 1.34 mm to the first jacket when seated. Moving the full plug vertically past a cell leaves only 0.25 mm and the installed roof blocks the path. Connect with the tray empty where possible. Confirm latch access and route the leads outboard. The straight trial wire corridor ends at X 10.9.

**J15 remains unresolved.** A boot filling the full PCB relief to X 12.65 and rising to Z 12 overlaps the tray by 1.15 mm. Measure the compact upward plug and cable turn. Aim for X ≤ 11.0 above the board in this region or provide a separate relief. This is a worst-case envelope test.

**Thermal interface is unqualified.** At the equator the remaining space on each side of a 2.8 mm probe is 0.60 mm at Ø18.5 or 0.85 mm at Ø18.0. A 0.25 lateral offset reduces the smaller nominal margin to 0.35 mm. Trial a soft electrically insulating saddle retained by the slot edges with compliant faces against the jackets. Keep cell loads off the sensor and leads. The saddle is not modelled. Verify actual cell wraps, insertion, removal, vibration, insulation, temperature tracking and response time before selecting thickness or releasing parts.

## Alternative J15 for internal service and an optional external port

Use one upward-facing PCB receptacle. The standard shell could have a continuous wall at the USB position. A service-port shell could retain the existing opening and use a removable internal lead instead. Both configurations would use the same PCB. This is a proposal for new CAD only.

A preliminary geometry check near **X 5.50, Y 94.00** used a 10 × 6.5 × 10 mm socket envelope (X × Y × Z). With the lid off, an 11 × 9 mm plug body extending 32 mm above the socket cleared the trial holder and carrier. With the lid closed, an 11 × 12 × 14 mm elbow above the socket reached Z 24, leaving 3.5 mm to the nominal lid underside. The 11 mm width leaves just 0.5 mm beside the tray. A trial Ø4 cable can drop through the existing PCB relief near X 5.5, Y 105.5. Retain clearance for this route if changing the PCB edge.

These are space reservations, not selected parts. Verify the footprint, edge and pad clearances, actual overmould, strain relief, bend radius, hand access and full harness path. Check USB data, power and CC operation in both orientations with the chosen panel assembly. The standard and optional arrangements are mutually exclusive in use.
