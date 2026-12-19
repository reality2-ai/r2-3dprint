#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
if [ "$#" = 0 ]; then set -- B14 B16 lid shoe carrier beam beam-15 beam-35 frame rail; fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
render() {
    "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true --export-format binstl -o "$2" -D "model=\"$1\"" case.scad
}
for name in "$@"; do
    if [ "$name" = lid ]; then
        render plain "$tmp/plain.stl"
        render mark "$tmp/mark.stl"
        "${PYTHON:-python3}" engrave.py "$tmp" stl/lid.stl
    elif [ "$name" = beam-15 ] || [ "$name" = beam-35 ]; then
        "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true --export-format binstl -o "stl/$name.stl" -D 'model="beam"' -D "tilt=${name#beam-}" case.scad
    else
        render "$name" "stl/$name.stl"
    fi
done
"${PYTHON:-python3}" clean.py "$@"
