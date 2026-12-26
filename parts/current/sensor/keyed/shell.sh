#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
"${PYTHON:-python3}" ../tree-solar/dovetail.py
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for key in B16-blank B14-blank; do
    "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true -D flat_cheeks=false --export-format binstl -o "$tmp/$key.stl" -D "model=\"$key\"" enclosure.scad &
    if [ "$key" = B16-blank ]; then first=$!; else second=$!; fi
done
"${OPENSCAD:-openscad}" --hardwarnings --export-format binstl -o "$tmp/tree-pocket.stl" -D 'model="tree-pocket"' enclosure.scad
wait "$first"
wait "$second"
for board in B14 B16; do
    "${PYTHON:-python3}" ../integral/clean.py "$tmp/$board-blank"
    "${PYTHON:-python3}" - "$tmp" "$board" <<'PY'
from pathlib import Path
import sys
import trimesh as tm
folder,board=Path(sys.argv[1]),sys.argv[2]
# Fuse the coplanar drafted cheeks in Manifold. CGAL's STL quantisation
# otherwise leaves microscopic cracks where the two flat planes coincide.
import numpy as np
blank=tm.load_mesh(folder/(board+'-blank.stl'))
cheeks=tm.load_mesh(Path('../tree-solar/socket-cheeks.stl'))
other=cheeks.copy().apply_transform(np.diag([-1,-1,1,1]))
solid=tm.boolean.union([blank,cheeks,other])
mesh=tm.boolean.difference([solid,tm.load_mesh(folder/'tree-pocket.stl')])
assert mesh.is_volume and mesh.body_count==1
mesh.export(Path('stl')/(board+'.stl'))
PY
done
