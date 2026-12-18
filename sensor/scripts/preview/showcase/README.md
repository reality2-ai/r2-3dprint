# MarikoNode 73 presentation viewer

This viewer uses **one** copy of the fitted [MarikoNode 73 GLB](../../../view/MarikoNode-73.glb). Studio and On bridge use the same parts at the same coordinates. The Solar demonstration moves the panel and rails together, with the disconnected leads hidden. Exploded separates the two assemblies for clarity. Vibration hides the main case to show the A2 pod. The bridge, scenery and anchor hardware are illustrative.

From the repository root, after [regenerating the fitted assembly](../../../compact.md#share-the-model) if needed, run

```sh
cd sensor/scripts/preview
npm ci
cd showcase
node check.mjs
python3 build.py ~/Downloads/MarikoNode-73.html
```

The HTML includes the mesh, scripts, brand artwork and textures. It works offline in a browser with WebGL 2. Upload the HTML to a private review directory as `index.html`. Replace the precompressed copy too if one is served. The view fragments are `#assembly`, `#solar`, `#radar`, `#vibration`, `#exploded` and `#bridge`. Save image exports a 2560-pixel PNG along the longest edge, with the concept label. Software rendering and reduced-motion preferences skip animated transitions.

The field finish uses procedural grime and surface roughness. Bridge placement uses the outer face and anchor coordinates of the fitted steel plate. The landscape is illustrative. The scene uses two CC0 assets from Poly Haven, [Lakeside](https://polyhaven.com/a/lakeside) by Greg Zaal (tonemapped panorama) and [Concrete](https://polyhaven.com/a/concrete) by Rob Tuytel (1K diffuse and OpenGL normal maps). The tree comes from the repository’s Mariko sticker artwork.
