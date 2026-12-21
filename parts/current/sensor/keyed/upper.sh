#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
for part in keeper upper-frame panel-rail; do
    "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true -D "model=\"$part\"" --export-format binstl -o "stl/$part.stl" upper.scad
    "${PYTHON:-python3}" ../integral/clean.py "$PWD/stl/$part"
done
