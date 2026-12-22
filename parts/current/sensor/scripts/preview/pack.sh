#!/bin/sh
# Generate viewer assets from the checked meshes in a temporary directory.
set -eu
cd "$(dirname "$0")"
src=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export NODE_PATH="${NODE_PATH:-$src/node_modules}"
cd "$work"
"${PYTHON:-python3}" "$src/../../keyed/web.py" keyed.json
"${PYTHON:-python3}" "$src/model.py" "$@"
"$NODE_PATH/.bin/esbuild" "$src/viewer.js" --bundle --minify --legal-comments=inline --outfile=out.js
python3 - "$src" "$@" <<'PY'
from pathlib import Path
from base64 import b64encode
import os,sys
src=Path(sys.argv[1])
page=(src/'page.html').read_text()
# Only RAK and the bracket use the native viewer. Keep the preset indices.
import json
models={15:'rak',16:'bracket-fit',17:'bracket-seat',22:'a3-bracket',24:'bracket-full'}
page=page.replace('__NATIVE_MODELS__',json.dumps({
    i:b64encode(Path(name+'.glb').read_bytes()).decode() for i,name in models.items()
}))
# Share the controls with the integral prototype, using the keyed CAD throughout.
clips=(src.parents[1]/'integral/template.html').read_text()
css=clips.split('<style>',1)[1].split('</style>',1)[0].replace('100dvh','100%')
page=page.replace('__VIEWER_STYLES__',css)
css=css.replace('body{',':host{')
markup=clips[clips.index('<main>'):clips.index('</main>')+7]
payload=Path('keyed.json').read_text()
page=page.replace('__CLIP_TEMPLATE__','<style>'+css+'</style>'+markup).replace('__CLIP_MODELS__',payload)
lic=(Path(os.environ['NODE_PATH'])/'three/LICENSE').read_text()
page=page.replace('__SCRIPT__','/*'+lic+'*/\n'+Path('out.js').read_text().replace('</script','<\\/script'))
tree = (src.parents[1]/'tree-solar/Tree-solar.html').read_text()
# Share the H2S geometry and controls without a second Three.js bundle.
markup = tree[tree.index('<style>'):tree.index('<script>')]
markup = markup.replace('body{',':host{').replace('100vh','100%').replace('position:fixed','position:absolute')
payload = tree.split('<script>',1)[1].split('</script>',1)[0]
page = page.replace('__TREE_TEMPLATE__',markup).replace('__TREE_DATA__',payload)
out=src.parents[1]/'view'
out.mkdir(exist_ok=True)
name='MarikoNode-73'
for part in ('clamp','bracket','entries','rak','bracket-fit','bracket-seat','pg7','r16','r16-compare','pod','a3-bracket','solar-gland','bracket-full','a3-pod','a3-open'):
    (out/f'MarikoNode-73-{part}.glb').write_bytes(Path(part+'.glb').read_bytes())
page=page.replace('<html lang="en">','<html lang="en" data-compact="true">')
page=page.replace('Sensor enclosure','73 mm · SEN0676 · H2S ASA').replace('MarikoNode · 3D','MarikoNode 73 · H2S ASA · 3D')
page=page.replace('Bare PCBs, panel and lock simplified · Seal and lens performance unverified.', 'Factory radar and lock shown as envelopes · Confirm fittings and seals on the bench.')
(out/(name+'.html')).write_text(page)
PY
"${PYTHON:-python3}" - "$src" <<'PY'
from pathlib import Path
import sys
src = Path(sys.argv[1])
sys.path.insert(0,str(src/'showcase'))
from solar import fitted_scenes
(src.parents[1]/'view/MarikoNode-73.glb').write_bytes(fitted_scenes('fitted.glb')[0])
PY
