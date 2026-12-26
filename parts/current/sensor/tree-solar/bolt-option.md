# Optional metal cradle pins

The current cradle and uprights can accept the following hardware in place
of the two printed transverse pins, subject to a physical fit trial:

- **2 × M6 × 90 mm partially threaded bolts**, nominal 18 mm threaded length.
- **4 × M6 flat washers**, ISO 7089, 6.4 mm bore and 12 mm outside diameter.
- **2 × M6 nylon-insert locknuts**, DIN 985, 10 mm across flats, 6 mm high.

This option is for the upper cradle joint. It does not replace the catches at
the case sockets. The existing printed pins remain the closer-fitting option.
No printed geometry or printer projects have changed.

Put a washer under the head and nut. Tighten only until snug: do not squeeze
the fork gaps closed to remove play. M6 has at least 0.85 mm radial clearance
in the existing 7.7 mm minimum-height bore. M8 does not fit that bore.

With the specified partial thread, the plain shank crosses all four
finger-to-lug shear interfaces. Thread/runout reaches the outer part of the
far fork; the entire bore is not on plain shank. Check the actual bolt's
thread length before buying or fitting it. The dimensions are based on an
[ISO 4014 M6 × 90 bolt](https://eshop.wuerth.de/Hexagon-bolt-with-shank-ISO-4014-steel-109-plain-SCR-HEX-ISO4014-109-WS10-M6X90/00526%20%2090.sku/en/US/EUR/),
[ISO 7089 washer dimensions](https://www.westfieldfasteners.co.uk/ZnFlk-300HV-Washer-M6.html)
and [DIN 985 locknut dimensions](https://www.challenge-europe.co.uk/wp-content/uploads/2020/09/SELF-LOCKING-NUTS.pdf).

[CAD verification](bolt-option-validation.json) covers B14 and B16, all nine
angle/heading combinations, both cradles, case fittings and the applicable
raised-lid exit corridors. It uses 1.8 mm washer thickness and a 4.15 mm head
envelope. Run `python bolt_option.py` in the normal CAD environment to repeat.

This is a clearance check, not a strength rating. Wrench access, actual fit,
retention, plastic creep and wind strength still need bench tests. A metal
pin does not strengthen the surrounding printed fork or case sockets.
