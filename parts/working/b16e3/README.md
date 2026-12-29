# B16E3 three-cell probe fit study

## B16E3-PH-R1 • TH1 trial only

**Hold for sample fit.** The proposed JCHL HL5*8.5B (C48735494) has Ø5 outside, Ø3.5 bore and 8.5 height. The [manufacturer drawing](https://datasheet.lcsc.com/datasheet/pdf/235727176704d470c5a2ec152f24c670.pdf?productCode=C48735494) gives diameter tolerance +0.05/−0.10 and height ±0.10; it does not dimension the individual lead openings at the divided end. Supplier fit and cost remain pending. The PCB and C143692 thermistor stay unchanged. All dimensions below are mm in KiCad coordinates, Z above the component face.

[probe.scad](probe.scad) cuts the same 6 X × 8 Y, R1 opening in both parts, centred on X53.50 Y85.70. The two leads run on 2.54 pitch along Y. Lower the empty tray vertically, keeping the spacer and probe free of the walls. Check the cover separately. The cover opening provides access above the installed probe.

The standoff starts **at the PCB**, not on the holder floor: its top is Z8.5, while the tray top is Z5.5. The thermistor body then rises above the standoff between the batteries. Fit the empty tray over the fixed probe before inserting cells; the vertical insertion check is for the plastic parts, not an assembled holder with batteries already fitted.

![Section through the actual tray and cover, showing the standoff rising from the PCB and thermistor between the battery jackets.](print-trial/board-up-section.png)

[Trial tray STL](print-trial/B16E3-TH1-trial-tray.stl) · [Trial cover STL](print-trial/B16E3-TH1-trial-cover.stl) · [CAD validation](print-trial/validation.json)

These separate study exports are supplied base-down and roof-down respectively, with their lowest face at Z0. They are not production B16 replacements and have not been sliced or physically fitted. Use the six PH-R1 support sites recorded in the validation, not the earlier E3 sites below. Resolve the F1 reserve and probe seating before treating the holder as ready for use.

| Check | Result |
|---|---|
| Centred spacer | 0.50 per X side and 1.50 per Y end. |
| Drawing maximum diameter | Ø5.05 leaves 0.475 per X side before print and alignment errors. |
| Example slide allowance | Ø5.10, ±0.25 registration and 0.10 inward print error per edge leave 0.10 X and 1.10 Y. These are trial allowances. Include any tilt in the registration budget. |
| Ø18.5 jackets, axes X42.25 and 64.75 at Z14.75 | Shortest distance from top rim to each jacket is 1.503. A 2.8 wide body at axis height leaves 0.60 each side, or 0.35 and 0.85 with a 0.25 lateral offset. |
| Maximum standoff with 0.25 X offset | Ø5.05 × 8.60 leaves 1.221 between the top rim and nearer jacket. This does not include battery-size or printed-seat variation. |
| Straight Ø0.54–0.66 leads | Outside span 3.08–3.20. Centred bore margin 0.21–0.15 per side before lead forming, pitch, bore tolerance or eccentricity. At Ø0.66 each nominal Ø0.90 hole leaves 0.12 radial play. |
| PCB seating | A flat annular foot projects over 0.37 of each Ø1.70 pad. The nearby GND via at X53.50 Y88.50 has just 0.10 nominal land clearance. Check solder, mask and actual foot relief for rocking or tilt. |

**Insulated contact needs a bench trial.** A bare centred probe has air gaps. If an 8 high body sits directly on this spacer its tip reaches Z16.5, but the actual body profile and sensing point are unconfirmed. Measure the installed samples. Support the cells on the tray independently. Trial two compliant, electrically insulating faces retained by the holder around the bead, clear of the spacer bore and leads. Allow for unequal gaps and jacket variation. Check contact on both sides with no lead deflection during fitting, cell changes and vibration. Verify insulation and temperature tracking against all three cells before relying on this arrangement. The fit model excludes the contact material, solder, forces and heat transfer.

### Recheck PH-R1

From the r2-3dprint root with OpenSCAD available and the sibling PH-R1 review environment installed, run

```sh
study="$PWD/parts/working/b16e3"
cd "../r2-pcbs/MEG Radar Sensor/ESP32/b16e3-ph-r1"
source env.sh
python3 -B "$study/fit_r1.py" --export "$study/print-trial"
```

[fit_r1.py](fit_r1.py) builds temporary meshes and uses the sibling tray review for board `7cd2907c`, including the six revised support sites and 304 front envelopes. It measures both slots, sweeps the spacer allowance and checks the seated standoff and full thermistor body separately, at nominal and maximum standoff dimensions with ±0.25 lateral shifts. That shift is a holder-clearance test, not a guarantee of foot seating on the PCB. The older review's Ø4 rim figures do not apply. Use TP15 before the tray and J4 and J2 before the cover. The existing F1 extra clearance allowance still needs a separate relief decision. No production exports are generated. Omit `--export` for a read-only check. The Python environment needs the native KiCad module plus the review's geometry packages and matplotlib for the section image.

## Earlier E3 reference only

The following placements, support sites and J15 notes apply to the earlier B16E3 board revision `e4906b9f`. Use the sensor CAD Python environment and run `python fit.py` with OpenSCAD available. The script builds both solids in a temporary folder. It reads the sibling r2-pcbs checkout and leaves all production geometry, print projects and board files alone.

Coordinates are KiCad X and Y in mm with Z above the PCB component face. The E3 front placements match the E2 reference envelopes with the U42 and height corrections used in the PCB team's fit review. The check covers 278 front placements, a clipped B16 shell and outline lid. It excludes lead dressing outside the trial corridors, solder fillets, the back of the PCB, deformation, assembly force and thermal performance.

### Geometry and assembly

- The 64 × 60 tray occupies X 11.50–75.50 and Y 55.70–115.70. Six trial insulating supports are 6 × 8 × 2.3, starting at X 18, 39 and 62 and Y 60 and 103. Confirm actual landing areas including exposed test points and vias before bonding.
- Three Ø18.5 × 69 cylinders sit at X 22.25, 42.25 and 64.75, Y 85.70, Z 14.75. Their tops reach Z 24.0. The nominal lid underside is Z 27.5. The end contact preload is intentional and excluded from the cell check. Recheck contact pressure, latching and polarity on a dummy assembly.
- Keep the [Vishay NTCLE101E3C90173](https://wwwlegacy.vishay.com/docs/29152/ntcle101e3c9017x.pdf) centred at X 53.50 Y 85.70, leads along Y at 2.54 pitch. Lower the empty tray straight over it. The 6 × 8 slot passes through both tray and roof. The screen includes a 0.5 allowance around the 2.8 × 3.5 envelope during insertion. The trial body centre at the cell axis and top at Z 18.75 assume an 8 mm body. Confirm the installed profile with the assembler.
- Both holder latches move to Y 70.70. The J2 side opening reaches X 13.25 over Y 77.50–86.50. The U12 relief covers X 73.50–75.50 over Y 79.70–86.70, raising the underside to Z 3.80 over the near pads that start at X 74.30.

### Open fit issues

**J2 must be connected before fitting the upper contact frame.** The [JST XH family drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) gives 9.8 mm assembled height. The trial plug extends to X 12.75 and Z 10.40, leaving 1.34 mm to the first jacket when seated. Moving the full plug vertically past a cell leaves only 0.25 mm and the installed roof blocks the path. Connect with the tray empty where possible. Confirm latch access and route the leads outboard. The straight trial wire corridor ends at X 10.9.

**J15 remains unresolved.** A boot filling the full PCB relief to X 12.65 and rising to Z 12 overlaps the tray by 1.15 mm. Measure the compact upward plug and cable turn. Aim for X ≤ 11.0 above the board in this region or provide a separate relief. This is a worst-case envelope test.

**Thermal interface is unqualified.** At the equator the remaining space on each side of a 2.8 mm probe is 0.60 mm at Ø18.5 or 0.85 mm at Ø18.0. A 0.25 lateral offset reduces the smaller nominal margin to 0.35 mm. Trial a soft electrically insulating saddle retained by the slot edges with compliant faces against the jackets. Keep cell loads off the sensor and leads. The saddle is not modelled. Verify actual cell wraps, insertion, removal, vibration, insulation, temperature tracking and response time before selecting thickness or releasing parts.

### Alternative J15 for internal service and an optional external port

Use one upward-facing PCB receptacle. The standard shell could have a continuous wall at the USB position. A service-port shell could retain the existing opening and use a removable internal lead instead. Both configurations would use the same PCB. This is a proposal for new CAD only.

A preliminary geometry check near **X 5.50, Y 94.00** used a 10 × 6.5 × 10 mm socket envelope (X × Y × Z). With the lid off, an 11 × 9 mm plug body extending 32 mm above the socket cleared the trial holder and carrier. With the lid closed, an 11 × 12 × 14 mm elbow above the socket reached Z 24, leaving 3.5 mm to the nominal lid underside. The 11 mm width leaves just 0.5 mm beside the tray. A trial Ø4 cable can drop through the existing PCB relief near X 5.5, Y 105.5. Retain clearance for this route if changing the PCB edge.

These are space reservations, not selected parts. Verify the footprint, edge and pad clearances, actual overmould, strain relief, bend radius, hand access and full harness path. Check USB data, power and CC operation in both orientations with the chosen panel assembly. The standard and optional arrangements are mutually exclusive in use.
