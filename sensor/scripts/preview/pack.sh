#!/bin/sh
# Generate viewer assets from the checked meshes in a temporary directory.
set -eu
cd "$(dirname "$0")"
src=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export NODE_PATH="${NODE_PATH:-$src/node_modules}"
cd "$work"
"${PYTHON:-python3}" "$src/model.py"
"$NODE_PATH/.bin/esbuild" "$src/viewer.js" --bundle --minify --legal-comments=inline --outfile=out.js
python3 - "$src" <<'PY'
from pathlib import Path
from base64 import b64encode
import os,sys
src=Path(sys.argv[1])
page=(src/'page.html').read_text()
for token,file in [('__MAIN__','MarikoNode.glb'),('__CUT__','cut.glb'),('__SOCKET__','socket.glb'),
                   ('__LOW__','15.glb'),('__HIGH__','35.glb'),
                   ('__SEAL__','seal.glb'),('__RAISED__','raised.glb'),('__FREE__','free.glb'),('__TRACKS__','tracks.glb'),('__ENTRIES__','entries.glb')]:
    assert page.count(token)==1
    page=page.replace(token,b64encode(Path(file).read_bytes()).decode())
lic=(Path(os.environ['NODE_PATH'])/'three/LICENSE').read_text()
page=page.replace('__SCRIPT__','/*'+lic+'*/\n'+Path('out.js').read_text().replace('</script','<\\/script'))
out=src.parents[1]/'view'
out.mkdir(exist_ok=True)
(out/'MarikoNode.html').write_text(page)
(out/'MarikoNode.glb').write_bytes(Path('MarikoNode.glb').read_bytes())
PY
