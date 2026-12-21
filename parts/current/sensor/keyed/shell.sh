#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for key in B16-blank B14-blank; do
    "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true --export-format binstl -o "$tmp/$key.stl" -D "model=\"$key\"" enclosure.scad &
    if [ "$key" = B16-blank ]; then first=$!; else second=$!; fi
done
for key in front-mark leaf-relief; do
    "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true --export-format binstl -o "$tmp/$key.stl" -D "model=\"$key\"" enclosure.scad
done
wait "$first"
wait "$second"
for board in B14 B16; do
    "${PYTHON:-python3}" ../integral/clean.py "$tmp/$board-blank"
    "${PYTHON:-python3}" - "$tmp" "$board" <<'PY'
from pathlib import Path
import sys
import trimesh as tm
folder,board=Path(sys.argv[1]),sys.argv[2]
mesh=tm.boolean.difference([tm.load_mesh(folder/(s+'.stl')) for s in [board+'-blank','front-mark','leaf-relief']])
assert mesh.is_volume and mesh.body_count==1
mesh.export(Path('stl')/(board+'.stl'))
PY
done
