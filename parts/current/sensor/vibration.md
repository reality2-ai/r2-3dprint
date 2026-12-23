# Removable vibration mount for MarikoNode 73

**Revision E bench prototype for the welded M10 plate.** Two metal strips
press the track lips against all four bolt heads. The strips and nuts stay
on the plate when the case lifts off. The keeper pin limits lift-off.

Use the matching Revision E tracks, plate, strips and A3 sleeve together.
Measure the [keeper centre](view/MarikoNode-73.html#DrawingFit) from the printed case. It sits 13 mm towards the bridge from the track clamping face and 6 mm above the bottom, leaving 2.5 mm below the Ø7 hole. Check this area for splitting and permanent deformation
during the bench trial. The fixed head has 0.5 mm nominal side clearance.

Choose [Main → Mount](view/MarikoNode-73.html#Mount) in the viewer.
Select B16 to include the A3 trial sleeve. The [fabricator drawing](view/MarikoNode-73.html#Drawing)
gives the plate, weld and strip dimensions. Use the [locking bar view](view/MarikoNode-73.html#SplitPin)
to compare the split pin and padlock. The [bracket GLB](view/MarikoNode-73-bracket.glb)
shows the fitted metalwork alone.

## Parts and fit

- Use the welded-plate pattern with four fully threaded M10 × 1.5 × 40
  studs, 16 mm across the flats and 6.4 mm heads. The prototype assumes
  an upper flat on each head, 75 mm between columns and 30 mm between
  rows. The alternative tapped M6 plate shares the pitch. Its model uses
  a Ø16 × 2 capture washer inside each track and a Ø18 × 2 stop washer
  outside. Check the bearing overlap before trialling that alternative.
- Make two 30 × 60 × 3 mm flat metal strips from pressure-strip.dxf.
  Each has two Ø11 clearance holes centred across its width, 15 mm
  from each end. Deburr both faces and keep them flat.
- Fit four M10 thin nuts, 16 mm across flats and 5 mm thick. The
  prototype requires free thread travel from 8.2 to 14.7 mm behind the
  heads. Check thread runout and actual nut dimensions.
- Each pair of studs must pass through the strip first, then take the
  nuts **before** the stud ends are fixed to the plate. In order from
  the wall outwards, the stack is plate, nut, strip, track lips, head.
  The captive hardware cannot be added over existing welded heads.
  Confirm weldability, fixturing, thread protection and corrosion control
  with the fabricator. Check the nuts turn freely after fabrication.

### Nut retention and clamping pressure

The trial has plain thin nuts against the strips, with no washers. Mark the
nut positions and check for rotation separately from loss of contact at
the printed lips. If the lips settle with no nut rotation, consider a disc
spring between each nut and strip. Measure the required force and travel
before selecting one. Recheck available thread, spanner clearance, release
travel and vibration response with the actual hardware. Agree on retention
before welding the captive hardware.

## Fitting and removal on the bench

1. Keep the pin out while adjusting. Back the nuts towards the wall
   and push both strips back. One full turn gives 1.5 mm nominal
   movement. The strips float and may need to be pushed by hand.
2. Lower the unit until both upper heads bear on the stops. Advance
   the nuts evenly towards the heads. The shell moves 0.8 mm away
   from the wall as the strips close on the lips. Maintain the level
   seating of the radar. Check for rocking, local crushing and slip.
3. Access the upper nuts from the ends and lower nuts from underneath.
   The CAD gauge allows a slim 4 mm thick spanner with 32 mm head
   diameter and 14 mm handle width over a 36° arc. Check the real
   tool, jaw engagement, ability to re-index and anchor clearances.
   Fit the transverse keeper and secure it through its Ø3.5 mm cross-hole.
   Use the Ø3 mm padlock shackle shown or, where security is unnecessary,
   trial a 3.2 × 16 mm 316 split pin. Insert from above and spread the legs
   below the shaft. Check for axial movement, snagging and rattle under
   vibration. Use a new split pin after each removal.
4. Support the case for removal. Remove the retainer and keeper, release all
   four nuts, push the strips back and lift clear. No lid access is needed.

The clamped model checks contact at eight lip faces. Contact alone
does not prevent sliding. Lateral restraint depends on friction and
sustained preload. The current pin still has play. Verify nut retention
and inspect for relaxation in the printed material after time, temperature
changes and vibration. No tightening torque, slip load or working load
has been established. The previous static study excludes this preload.

## Verify vibration transfer

The B14 layout places the ADXL355 near the middle of the PCB, about
52 mm from the nearest mounting screw. The PCB sits on four posts with
seats 40.7 mm above the case floor. Inspect the posts and fasteners, and
secure the battery, leads, keeper and chosen retainer against independent motion.
The board and housing can flex even if there is no visible play at the
tracks. See [Analog Devices on mounting and enclosure resonances](https://www.analog.com/en/resources/technical-articles/design-a-good-vibration-sensor-enclosure.html).

- Define the required frequency range, allowable amplitude and phase
  error, and repeatability before accepting the design. For a bench
  comparison, fix a reference accelerometer directly to the driven
  mounting surface adjacent to the plate. Match axes and synchronise
  both recordings. Use continuous waveforms with enough bandwidth.
- Compare frequency response on all three axes over the intended band.
  Check for resonant peaks, signal loss, phase lag and rattling. Repeat
  with the battery, cables, installed lock and each intended panel setup.
  Compare with the panel removed to identify panel motion.
- Repeat after removing and refitting the case and after thermal cycling.
  If results differ, measure at the plate, shell and PCB in turn to
  locate the flexible joint. A separate rigid sensor carrier or a
  bridge-mounted accelerometer may be needed.
- Review actual mounting, positive retention, preload and site loads
  before deployment. The CAD checks establish geometric fit only.
