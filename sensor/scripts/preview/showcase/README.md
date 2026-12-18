# MarikoNode 73 presentation viewer

This viewer uses **one** copy of the full B16 [MarikoNode 73 GLB](../../../view/MarikoNode-73.glb). Studio and On bridge use the same parts at the same coordinates. The Solar demonstration moves the panel and rails together, with the disconnected leads hidden. Exploded separates the two assemblies for clarity. Vibration hides the main case to show the A2 pod. The bridge, scenery, weathered red single-cab ute and anchor hardware are illustrative.

**On bridge**, the default page and `#bridge` open on the mounted sensor. The ute faces +Z and travels on the +X side of the centre line, the driver's left. **View B16** opens a close-up of the installation. **Show bridge span** opens the wide shot at `#span`. Both views orbit the same sensor on the outside face of the kerb.

The ute is an original model inspired by the [red 1982 Hilux in the first Crumpy and Scotty ad](https://www.toyota.co.nz/about-toyota/toyota-news/2020/august/where-are-crumpys-bush-bashing-river-running-hiluxes/). Append `?dog=1#span` to include a black-and-white heading dog sitting in the tray. **View dog** opens the close-up at `?dog=1#dog`. **Show bridge span** returns to the road. The standard link omits the dog and its close-up control.

From the repository root, after [regenerating the fitted assembly](../../../compact.md#share-the-model) if needed, run

```sh
cd sensor/scripts/preview
npm ci
cd showcase
node check.mjs
python3 build.py ~/Downloads/MarikoNode-73.html
```

The HTML includes the mesh, scripts, brand artwork and textures. It works offline in a browser with WebGL 2. Upload the HTML to a private review directory as `index.html`. Replace the precompressed copy too if one is served. The view fragments are `#assembly`, `#solar`, `#radar`, `#vibration`, `#exploded`, `#bridge`, `#installation` and `#span`. The page has no download controls. Software rendering and reduced-motion preferences skip animated transitions.

The field finish uses procedural grime and surface roughness. Bridge placement uses the outer face and anchor coordinates of the fitted steel plate. The landscape is illustrative. The scene uses two CC0 assets from Poly Haven, [Lakeside](https://polyhaven.com/a/lakeside) by Greg Zaal (tonemapped panorama) and [Concrete](https://polyhaven.com/a/concrete) by Rob Tuytel (1K diffuse and OpenGL normal maps). The tree comes from the repository’s Mariko sticker artwork.
