# MarikoNode 73 presentation viewer

This viewer uses **one** copy of the full B16 [MarikoNode 73 GLB](../../../view/MarikoNode-73.glb). Studio and On bridge use the same parts at the same coordinates. The Solar demonstration hides disconnected leads. On the clipped mount the stop comes out and the P105 slides towards the bridge. On the bolted mount the panel and rails slide out together towards the logo. Exploded separates the two assemblies for clarity. Vibration hides the main case to show the [A3 slide-in RJ45 trial](../../../a3.md). The bridge, scenery, weathered red single-cab ute and anchor hardware are illustrative.

The default **Clipped** option uses the [current H2S solar mount](../../../tree-solar/). The shell, lid, front tree, antenna brace, eight clips and four board screws come from the [shared B16 assembly](../../../keyed/Keyed-B16.glb). The branching uprights, one-piece cradle, two pins and panel stop come from the print project's CAD. The previous split mount stays in the inspection viewer for the A1 mini. Switching cases preserves the camera and the panel or pod detail. Append `-bolted` for the earlier case or `-clipped` to any scene link, such as `#bridge-clipped` or `#exploded-clipped`.

**On bridge** is the default scene. The camera opens on the B16 mounted on the outside face of the kerb. Drag to orbit around the sensor, zoom out to see the span, or reset to return to the close-up. **Studio** provides the assembly, solar, radar, vibration and exploded controls.

**Solar tilt** appears on the bridge and in the Studio assembly and Solar views. Left slopes towards the service ports, Right towards the antennas, and Away towards the river. Both mounts support 15°, 25° and 45°. The clipped mount uses a reversible short and tall pair for left or right. For Away choose **Low** for rear lid access or **Tall** for access from either end. Take the unit off the bridge before withdrawing the panel.

Open `#bridge-clipped?side=antenna` to start on the antenna side and see the gold brace on the upright. The usual bridge link still opens on the connector side.

The link includes your selection, for example `#bridge-clipped?tilt=left-25` or `#solar-bolted?tilt=right-45`. The default is 25° away with the low uprights. Append `?height=tall` or `?tilt=away-45&height=tall` for the taller pair. The additional fitted positions come from [solar.py](solar.py), using the keyed assembly, bolted supports and P105 cable paths. The shell and bridge stay fixed when you change the tilt.

The heading dog rides in the tray of the ute in the background. The ute faces +Z and travels on the +X side of the centre line, the driver's left. The ute is an original model inspired by the [red 1982 Hilux in the first Crumpy and Scotty ad](https://www.toyota.co.nz/about-toyota/toyota-news/2020/august/where-are-crumpys-bush-bashing-river-running-hiluxes/).

From the `parts/current` directory, using the sensor CAD Python environment with Trimesh and Manifold and after [regenerating the fitted assembly](../../../compact.md#share-the-model) if needed, run

```sh
cd sensor/scripts/preview
npm ci
cd showcase
python3 build.py ~/Downloads/MarikoNode-73.html
node check.mjs ~/Downloads/MarikoNode-73.html
```

The HTML includes the mesh, scripts, brand artwork and textures. It works offline in a browser with WebGL 2. Upload the HTML to a private review directory as `index.html`. Replace the precompressed copy too if one is served. The two scenes are `#bridge` and `#assembly`. Studio also accepts `#solar`, `#radar`, `#vibration` and `#exploded`. Older bridge links open on the sensor. The page has no download controls. Software rendering and reduced-motion preferences skip animated transitions.

The field finish uses procedural grime and surface roughness. Bridge placement uses the outer face and anchor coordinates of the fitted steel plate. The landscape is illustrative. The scene uses two CC0 assets from Poly Haven, [Lakeside](https://polyhaven.com/a/lakeside) by Greg Zaal (tonemapped panorama) and [Concrete](https://polyhaven.com/a/concrete) by Rob Tuytel (1K diffuse and OpenGL normal maps). The tree comes from the repository’s Mariko sticker artwork.
