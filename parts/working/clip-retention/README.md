# A1 mini upright clip trial

**[LoRa-linked-A1-mini.3mf](LoRa-linked-A1-mini.3mf)** is the latest single-brace trial. The orange areas in the section show the new material joining each bearing block to its mounting fork and outer jaw. The release slots end in a round at about 5.1 mm from the post face. Test the squeeze and spring return before fitting the antennas. The earlier [reinforced brace](LoRa-reinforced-A1-mini.3mf) has longer free prongs if this one takes too much effort to release.

![Section showing the added links in orange and the posts in grey](linked-section.png)

 The three-dot trial held Roy’s LoRa whip upright at 37 mm from the end wall, but the curved arms flexed easily at the bar. This plate contains just the revised brace. Keep the existing cable guide and solar uprights.

Both antenna cradles now have wider shoulders. The bar and roots are up to 5.6 mm thick and taper to the original 4 mm tips. LoRa stays at 37 mm, Wi-Fi at 40 mm. Both seats assume a 14 mm shaft. Print flat in PETG on textured PEI with a 0.4 mm nozzle, 0.20 mm layers and supports off.

Seat the mounting hooks first. Support the hinge while guiding the whip through the mouth. Check that the tips spread and spring back without the whole jaw bending at the bar. Stop if the socket moves or the arm shows whitening or cracking.

## Earlier reach comparison

Open **LoRa-fit-A1-mini.3mf** as a Bambu Studio project. The three antenna braces share the stronger post hooks and the original Wi-Fi seat. Use one brace per box. The fourth object is the matching cable guide. Disable any unwanted objects before slicing. Use the saved flat orientation on textured PEI with PETG, 0.4 mm nozzle, 0.20 mm layers and supports off.

| Recessed dots | LoRa centre from flat antenna wall | Change from the current 40 mm brace |
|---|---:|---:|
| 1 | 39 mm | 1 mm closer |
| 2 | 38 mm | 2 mm closer |
| 3 | 37 mm | 3 mm closer |

Measure with the antenna upright and free of the clip. Add half the shaft diameter to the gap from the wall to the nearest side of the shaft. Check at the jaw height, about 34 mm above the pivot. All three seats assume a 14 mm shaft. The earlier **Upright-clips-A1-mini.3mf** trial used 40 mm and the same cable guide.

Turn the print over with dots down and the offset jaw towards the tree logo. Fit the brace first. Check that both hooks have sprung behind the uprights, then pull gently to check retention. Support the antenna hinge while seating the shaft. It should stand upright without pressure on the socket. To release, remove the shaft from the jaws, press the brace towards the case, squeeze both hook tips together and withdraw.

Rebuild the linked brace with `python test_plate.py` in the sensor CAD environment. Use `--reinforced` for the previous brace or `--offsets` for the earlier reach comparison. The checks use a matching pivot location for each trial and prescribed flex for the insertion paths. Actual reach, grip and release force need a physical check. This trial leaves both standard printer projects unchanged.
