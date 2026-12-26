#!/bin/sh
# Generate viewer assets from the checked meshes in a temporary directory.
set -eu
cd "$(dirname "$0")"
src=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export NODE_PATH="${NODE_PATH:-$src/node_modules}"
cd "$work"
"$NODE_PATH/.bin/esbuild" "$src/viewer.js" --bundle --minify --legal-comments=inline --outfile=out.js
if [ "${1:-}" != --viewer-only ]; then
    # The fitted scene reads the keyed brace and both battery assemblies.
    "${PYTHON:-python3}" "$src/../../keyed/web.py" keyed.json
    "${PYTHON:-python3}" "$src/model.py" "$@"
    "${PYTHON:-python3}" - "$src" <<'PYTHON'
from pathlib import Path
import sys
src = Path(sys.argv[1])
out = src.parents[1]/'view'
out.mkdir(exist_ok=True)
for part in ('clamp','bracket','entries','rak','bracket-fit','bracket-seat','pg7','r16','r16-compare','pod','a3-bracket','solar-gland','bracket-full','a3-pod','a3-open'):
    (out/f'MarikoNode-73-{part}.glb').write_bytes(Path(part+'.glb').read_bytes())
sys.path.insert(0,str(src/'showcase'))
from solar import fitted_scenes
(src.parents[1]/'view/MarikoNode-73.glb').write_bytes(fitted_scenes('fitted.glb')[0])
PYTHON
else
    export VIEWER_ONLY=1
fi
"${PYTHON:-python3}" "$src/inspection.py"
