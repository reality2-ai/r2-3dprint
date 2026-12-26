# Heltec router: shared sensor clip fit sample

This sample now uses the **exact sensor-box ribbed clip** and the current production router catch. The earlier small custom clip has been superseded. The full case is supplied in the [main router projects](../../../router-heltec/).

![Closed case; blue parts are shared sensor clips](images/closed.png)
![Vertical opening](images/open.png)

Try the [H2S PETG fit project](Router-clip-fit-H2S.3mf) first (about **29 minutes / 4.8 g**), or print one [base coupon](stl/base-coupon.stl), [lid coupon](stl/lid-coupon.stl) and [clip](stl/clip.stl). Fit the lid slab to the wall and slide the clip over it into the catch. Check insertion, release and retention without levering against the display. The [slice report](coupon-print-validation.json) gives the current estimate.

The supplied full [base](stl/base.stl) and [recessed lid](stl/lid.stl) match production; use four clips. Two sit at the front and two at the rear. All four pads are 1 mm shorter at the bottom; the power opening is 1 mm lower at the top, preserving a clear 14 × 9 mm aperture. Four 3 mm pegs fit 3.6 mm blind sockets. Remove all four clips before lifting the lid vertically.

Print PETG, 0.4 mm nozzle, 0.2 mm layers and four walls on the supplied print faces. Keep the clips on their sides. The 12.5 mm catch mouths bridge between their side cheeks; inspect these roofs and the USB-pocket bridge. Remove brim from contact surfaces. The coupon starts 14 mm up the full case wall and retains its 0.2 mm layer phase.

Geometry checks verify zero seated overlap, individual engagement under 0.3 mm lid lift and 0.5 mm outward pull, and clearance for the hardware and full power-opening insertion path. They do not predict insertion force, fatigue, heat creep or weather sealing. Physical fit and strength tests remain required.

Use Python with NumPy, trimesh and manifold3d, plus OpenSCAD. From this folder run `python3 build.py --check-only` to check the current exports, or `python3 build.py` to regenerate the sample. Rebuild the coupon project with `python3 print_coupon.py` and Bambu Studio Flatpak installed. The production lid exporter is faster than the study's native CAD export.

Refresh renders from the repository root with `python3 parts/current/router-heltec/scripts/render_views.py`, using `r2-3dprint-tools:local`.
