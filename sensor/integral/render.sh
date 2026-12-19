#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
if [ "$#" = 0 ]; then set -- B14 B16 front-inlay lid shoe carrier beam beam-15 beam-35 frame rail; fi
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
        render lid-fill "$tmp/lid-fill.stl"
        "${PYTHON:-python3}" branding.py "$tmp" lid
    elif [ "$name" = B14 ] || [ "$name" = B16 ]; then
        render "$name-blank" "$tmp/$name-blank.stl"
        "${PYTHON:-python3}" clean.py "$tmp/$name-blank"
        render front-mark "$tmp/front-mark.stl"
        render leaf-relief "$tmp/leaf-relief.stl"
        "${PYTHON:-python3}" branding.py "$tmp" "$name"
    elif [ "$name" = beam-15 ] || [ "$name" = beam-35 ]; then
        "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true --export-format binstl -o "stl/$name.stl" -D 'model="beam"' -D "tilt=${name#beam-}" case.scad
    else
        render "$name" "stl/$name.stl"
    fi
done
"${PYTHON:-python3}" clean.py "$@"
