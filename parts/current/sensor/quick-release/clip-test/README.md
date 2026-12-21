# Archived trial · Removable lid clip trial

**For a new build, use the [current clipped H2S project and plate guide](../../keyed/#one-h2s-project).** The instructions below refer to the earlier trial.

[Compare the sections](compare.html) · [H2S test plate](../../../../archive/sensor/quick-release/Lid-clips-H2S.3mf) · [Ribbed clip STL](ribbed.stl)

This trial fits the **Quick-release** B14 and B16 rim and lid. The integral-tab case has different pockets. The full projects still contain the original smooth clip.

The single-colour ASA plate contains one short rim section, one matching lid section and two interchangeable clips, printed on their sides. Studio estimates 8.3 g and 53 minutes. No pivot hardware is required. Use a short length of the existing 4 mm OD silicone tube for the sealing trial.

1. Try each clip dry. Squeeze the sections together and slide the clip in until the lower toe catches. Check for sag inside the rim pocket.
2. Repeat with the same tube in the channel. Compare resistance to an upward pull on the lid and an outward pull on the clip, without pressing the release. Check that both sections stay seated.
3. Squeeze the lid down, flex the lower toe down and withdraw the clip. Repeat several times. Watch for whitening, cracking or permanent spread. The ribbed design may take more effort to release.

Both versions retain a 0.45 mm detent and 0.05 mm nominal take-up. The trial thickens the spine from 3.25 to 4.10 mm and the lower arm from 2.15 to 2.50 mm. Two tactile ribs identify it. The steeper retaining face reduces free travel before the toe catches. The actual holding force, long-term behaviour and sealing of a complete enclosure still need testing.

Run `python3 compare_clips.py` from the parent folder with its CAD and H2S dependencies. This checks all eight locations with the trial clip, regenerates the sections and slices the comparison plate. The eight-clip case uses one clip design throughout.
