# MarikoNode 73 presentation viewer

[Open the rebuilt offline bridge and Studio viewer](../../../view/MarikoNode-73-bridge.html).

This viewer uses **one** copy of the full B16 [MarikoNode 73 GLB](../../../view/MarikoNode-73.glb). Studio and On bridge use the same parts at the same coordinates. The Solar demonstration hides disconnected leads. The P105 bows over two fixed stops and slides towards the bridge. Exploded separates the two assemblies for clarity. Vibration hides the main case to show the [A3 slide-in RJ45 trial](../../../a3.md). The bridge, scenery, weathered red single-cab ute and anchor hardware are illustrative.

The clipped case uses the [current H2S solar mount](../../../tree-solar/). The shell comes from the current B16 print mesh, including its dovetail sockets. The lid, front tree, antenna brace, eight clips and four board screws come from the [shared B16 assembly](../../../keyed/Keyed-B16.glb). The branching uprights, one-piece cradle and two pins come from the print project's CAD. The separate keyed viewer retains the A1 mini split mount. Shared links to earlier cases now open the clipped model.

[Shared finishes](finishes.js) give Full 3D Inspection, Studio and On bridge soft white housings and supports with a subtle cream ASA tint, blue clips and front tree, charcoal grey cables, dark rubber seals and steel fittings. The steel bridge bracket uses the metal finish. The separate printed timber mount appears in Full 3D Inspection. The bridge scene adds road splash near the base, streaks below the lid and a seagull dropping on the solar panel. These changes only affect rendering.

The Voltaic panel shares its [dark-grey dimpled finish](voltaic.js) with Full 3D Inspection: rounded depressions on a 2 mm hexagonal pitch, stronger specular highlights and a dark-orange panel lead. Its opaque laminate hides the older blue cell grid. Panel-local texture coordinates keep the dimples and splash origin fixed through all nine tilts and the bow-and-slide demonstration. The bird dropping’s trailing streak rotates toward the panel’s low edge for left, right and outward tilts. Other cables retain their charcoal finish. [Finish and publication checks](finish-validation.json).

Choose a swatch to change the front tree, lid clips, antenna brace, both solar pins together. Blue is the default. The other options are grey, black, brown and green. On the website the selection is saved in the address, for example `?colour=green#bridge-clipped?tilt=left-25`. The swatches hide in views without these parts.

**On bridge** is the default scene. The camera opens on the B16 mounted on the outside face of the kerb. Drag to orbit around the sensor, zoom out to 3 m for a wider view, or reset to return to the close-up. The orbit limits adapt to the viewport to keep both ends of the bridge out of shot. **Studio** provides the assembly, solar, radar, vibration and exploded controls.

**Bird poop** switches the panel dropping on or off in the bridge scene. It starts on; the link remembers an off selection as `?poop=off` in the scene hash, alongside any tilt choice. The selection survives switching to Studio and back. Panel texture and general weathering are unchanged.

**Solar tilt** appears on the bridge and in the Studio assembly and Solar views. Left slopes towards the service ports, Right towards the antennas, and Away towards the river. Choose 15°, 25° or 45°. Swap the sideways pair for left or right. Outward tilt allows rear lid exit only. Take the unit off the bridge before withdrawing the panel.

Open `#bridge-clipped?side=antenna` to start on the antenna side and see the blue brace on the upright. The usual bridge link still opens on the connector side.

The link includes your selection, for example `#bridge-clipped?tilt=left-25` or `#solar-clipped?tilt=right-45`. The default is 25° away with the low uprights. The nine fitted positions come from [solar.py](solar.py), using the same uprights as the H2S project. The shell and bridge stay fixed when you change the tilt.

The heading dog rides in the tray of the ute in the background. The ute faces +Z and travels on the +X side of the centre line, the driver's left. The ute is an original model inspired by the [red 1982 Hilux in the first Crumpy and Scotty ad](https://www.toyota.co.nz/about-toyota/toyota-news/2020/august/where-are-crumpys-bush-bashing-river-running-hiluxes/).

The tyres flatten at the road and bulge slightly above the contact patch. A short rotational blur suggests motion in a still photograph. On browsers with floating-point render targets, the wheel blur and Studio contact shadows stay active while you orbit or zoom.

From the `parts/current` directory, using the sensor CAD Python environment with Trimesh and Manifold and after [regenerating the fitted assembly](../../../compact.md#share-the-model) if needed, run

```sh
cd sensor/scripts/preview
npm ci
cd showcase
python3 build.py
node check.mjs ../../../view/MarikoNode-73-bridge.html
```

For material or interface changes only, `python3 build.py --viewer-only` reuses the existing embedded CAD, all nine tilt meshes and scenic textures verbatim. Run the same `check.mjs` command afterwards.

The default output is the tracked `view/MarikoNode-73-bridge.html`; pass an output
path to build another copy. The HTML includes the mesh, scripts, brand artwork and textures. It works offline in a browser with WebGL 2. Upload the HTML to a private review directory as `index.html`. Replace the precompressed copy too if one is served. The two scenes are `#bridge` and `#assembly`. Studio also accepts `#solar`, `#radar`, `#vibration` and `#exploded`. Older bridge links open on the sensor. The page has no download controls. Software rendering and reduced-motion preferences skip animated transitions.

The field finish uses procedural grime and surface roughness. Water stains on the dark solar laminate use one quarter of the general weathering strength, keeping its dimples and reflections visible. The enclosure weathering and small seagull mark retain their existing finish. Bridge placement uses the outer face and anchor coordinates of the fitted steel plate. The landscape is illustrative. The scene uses two CC0 assets from Poly Haven, [Lakeside](https://polyhaven.com/a/lakeside) by Greg Zaal (tonemapped panorama) and [Concrete](https://polyhaven.com/a/concrete) by Rob Tuytel (1K diffuse and OpenGL normal maps). The tree comes from the repository’s Mariko sticker artwork.
