#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p stl
for part in side deck key; do
   "${OPENSCAD:-openscad}" --hardwarnings -D asa_webs=true -D "model=\"$part\"" --export-format binstl -o "stl/$part.stl" mount.scad
   "${PYTHON:-python3}" ../integral/clean.py "$PWD/stl/$part"
done
