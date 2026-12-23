# Archived Heltec accessories

For a new print use the [current Heltec projects](../../../router-heltec/). These older accessories are preserved with their original mating geometry. The smooth lid and two fit samples are here for reference. The conversion includes its own snapshot of the enclosure source. Run the individual scripts from this archive directory.

### DFR1195 conversion: holder, screen blank or replacement lid

Use the existing Heltec **base and port covers**. Print the holder and choose
one way to close the display opening:

- [DFR1195 holder STL](stl/router-heltec-dfr1195-holder.stl)
- [Clip-in screen blank STL](stl/router-heltec-screen-blank.stl): reuse the existing lid; the smaller print
- [Lid without a display opening STL](stl/router-heltec-lid-no-window.stl): optional complete replacement
- [Wi-Fi antenna-hole blank STL](stl/router-heltec-wifi-antenna-blank.stl): closes the unused rear opening

The removable screen blank uses the **same reinforced spring-finger profile as
the side covers**. Its 36 × 21.6 mm face overlaps the 33.6 × 19.2 mm opening by
1.2 mm on each side and sits 1.2 mm above the lid. Four fingers locate and preload
the edges; the two longer side fingers hook beneath the 2.4 mm lid. Their roots
retain the existing fillets. The cover reaches 4.8 mm below the lid top and
clears the modelled DFR1195 components and USB cable.

Print the cover **outer face flat on the bed, fingers upward**, in PETG, with
the same settings as the side covers. Its total printed height is 6 mm. Fit it
from outside with the lid removed so the fingers can be checked underneath.
For removal, release the two hooked fingers from inside rather than levering
the face. Clip grip and removal force still need a physical print trial.

![Screen blank, flat print face underneath and clips upward](images/screen-blank.png)
![Screen blank fitted to the existing Heltec lid](images/screen-blank-installed.png)

The **Wi-Fi antenna blank** has a **12 mm solid outer cap** to cover the user's
slightly oval printed opening. A **4.8 mm tapered tip**, **6 mm split stem** and
four flexible fingers guide it through the nominal 6.5 mm hole. The fingers
have a 6.8 mm retaining lip behind the 4 mm reinforced wall. Four 1.2 mm slots
allow them to move independently. It closes the left Wi-Fi position; the
right LoRa antenna remains in use.

Print it in **PETG, broad outer face on the bed, fingers upward**, without
supports. Overall size is 12 mm diameter × 7.6 mm high; the cap stands 1.6 mm
outside the wall. Install gently from outside with the lid off. Release the
fingers from inside to remove it. The actual oval dimensions are unknown: the
check uses a 7 × 5.8 mm oval in both orientations and a 0.15 mm inward shift
of each finger as a clearance proxy, not a flex/force prediction. Check the
physical fit without forcing the fingers; this is a hole cover, not a gasket.

![Antenna blank with four flexible split fingers](images/wifi-antenna-blank.png)
![Blank fitted over the unused rear Wi-Fi hole](images/wifi-antenna-blank-installed.png)

The optional replacement lid retains the Mariko tree recess and fits the existing logo inlay. Its
screen opening is filled; the screw pattern and case fit are unchanged. This is
different from the existing *plain lid*, which omits the logo but retains a
screen opening. The DFR1195 screen is inside the closed case.

![DFR1195 installed with its USB cable routed through the right bay](images/dfr1195-service.png)
![Four screw posts on the removable holder](images/dfr1195-holder.png)
![Matching lid with the display opening filled](images/dfr1195-closed.png)

The DFR1195 is turned **90 degrees**, with USB-C facing the right cable bay.
Its 73 × 45 mm PCB occupies X=40..85 and Y=65..138 mm. The holder attaches to the
**two existing Heltec cradle bosses**, with four **M2.5 corner screws** on the
manufacturer's **66 × 38 mm** pattern. The PCB underside is at Z=20.4 mm, the
same height as the original DFR1195 router. The estimated 8.5 mm headers have
**1.5 mm clearance below the lid**. No PCB-edge clips are needed.

The user measured approximately **40 mm from the connected board edge to the
cable bend**. The model reserves that entire straight run before an 8 mm-radius
turn toward the Pi, followed by a second bend to the upper internal USB-A port.
The model uses a 20 × 12 × 8 mm USB-C plug body, followed by 20 mm of straight
4 mm-diameter cable. Only the combined 40 mm run is user-measured; the split,
width, height and bend radius are provisional. The modelled cable clears the
case, both antenna fittings, Pi, unused GPS bosses, board and holder with the
lid closed. Check the actual cable's stiffness and routing before fastening
the lid; the printed holder does not constrain the cable to the preview path.

Print the **46 × 74 × 15 mm holder flat, posts upward**. Use the existing PETG
profile, 0.2 mm layers and four perimeters. It has a 3 mm frame, 8 mm-wide rails
and tapered post roots; no supports are needed for the holder. Print the lid
with its flat underside on the bed and tree recess upward, as for the Heltec
lid. The 2 mm underside USB relief still needs a short bridge.

1. Remove the Heltec cradle, GPS tray and GPS retaining bridge; their base
   bosses stay in place.
2. Orient the holder's two case fastening holes over the existing Heltec bosses.
   Fasten the empty holder using **two M2.5 × 6 mm screws** through its 2.8 mm
   clearance holes. The 3 mm frame leaves about 3 mm screw engagement.
3. Place the DFR1195 display upward, USB-C toward the right cable bay. Use
   **four M2.5 × 6 mm screws** in its corner holes. The holder has 2.1 mm pilot
   holes, 7 mm deep; the 1.6 mm PCB leaves about 4.4 mm screw engagement. Seat
   gently and check thread fit in your print.
4. Connect USB and antenna leads. Route the USB cable down the right bay to the
   upper internal Pi socket, giving it the full 40 mm straight allowance.
5. Check header/plug clearance and close with the existing lid screws. Use
   either the existing lid with its screen blank fitted, or the new lid without
   a display opening.

The board outline and mounting pattern come from the
[DFRobot layout](https://dfimg.dfrobot.com/wiki/22836/DFR1195_lorawan-esp32-s3_layout_V1.0.pdf).
Component envelopes and heights inherit the [original router](../router/),
with an added provisional 3 mm underside pin allowance. Physical board fit,
thread fit and cable routing remain print-trial checks.

[Editable holder and assembly](src/dfr1195_adapter.scad),
[editable screen blank](src/screen_blank.scad),
[editable lid](src/no_window_lid.scad) and
[validation report](test/dfr1195-validation.json) are provided. Rebuild only this
conversion with `python3 scripts/build_dfr1195_adapter.py` from `router-heltec/`.
Build the screen blank with `python3 scripts/build_screen_blank.py`; its
[validation report](test/screen-blank-validation.json) checks all four spring
contacts, both hooks independently, aperture coverage and clearance to the
DFR1195 assembly. Build the antenna blank with
`python3 scripts/build_antenna_blank.py`; its
[validation report](test/antenna-blank-validation.json) checks all four hooks,
nominal and oval clearance proxies, cap coverage and printable slopes.
The [antenna blank source](src/antenna_blank.scad) exposes stem, tip, slot and cap
dimensions for tuning to the actual oval. Validation checks meshes, all six screw
holes and bearing heights, case/board/cable clearance, screwdriver access and
solid material across the former display window. Existing Heltec exports and
the original `router/` design remain available.
