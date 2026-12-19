#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
if [ "$#" = 0 ]; then set -- clasp pin B14 B16 lid shoe carrier beam frame rail; fi
for name in "$@"; do
    "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true --export-format binstl -o "stl/$name.stl" -D "model=\"$name\"" case.scad
done
"${PYTHON:-python3}" clean.py "$@"
