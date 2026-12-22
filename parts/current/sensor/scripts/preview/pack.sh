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
for token,file in [('__MAIN__','MarikoNode.glb'),('__CUT__','cut.glb'),('__SOCKET__','socket.glb'),
                   ('__LOW__','15.glb'),('__HIGH__','45.glb'),
                   ('__SEAL__','seal.glb'),('__RAISED__','raised.glb'),('__FREE__','free.glb'),('__TRACKS__','tracks.glb'),('__ENTRIES__','entries.glb')]:
    assert page.count(token)==1
    page=page.replace(token,b64encode(Path(file).read_bytes()).decode())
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
extra="','".join(b64encode(Path(n+'.glb').read_bytes()).decode()
                  for n in ['joints','clamp','loose','tight','bracket','rak','bracket-fit','bracket-seat','pg7','r16','r16-compare','pod','a3-bracket','solar-gland','bracket-full','a3-pod','a3-open','b14','clamp-b14'])
page=page.replace("];</script>", ",'"+extra+"'];</script>",1)
for part in ('clamp','bracket','entries','rak','bracket-fit','bracket-seat','pg7','r16','r16-compare','pod','a3-bracket','solar-gland','bracket-full','a3-pod','a3-open'):
    (out/f'MarikoNode-73-{part}.glb').write_bytes(Path(part+'.glb').read_bytes())
page=page.replace('<html lang="en">','<html lang="en" data-compact="true">')
page=page.replace('Sensor enclosure','73 mm · SEN0676 · H2S ASA').replace('MarikoNode · 3D','MarikoNode 73 · H2S ASA · 3D')
page=page.replace('Bare PCBs, panel and lock simplified · Seal and lens performance unverified.', 'Factory radar and lock shown as envelopes · Confirm fittings and seals on the bench.')
(out/(name+'.html')).write_text(page)
(out/(name+'.glb')).write_bytes(Path('fitted.glb').read_bytes())
PY
