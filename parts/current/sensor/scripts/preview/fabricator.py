"""Package the welded bracket drawing and the separate printable fit kit."""
import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from share import NAME, SENSOR, bracket_parts


SHEETS = ('overview', 'welded-bracket', 'keeper-pin', 'keeper-fit')
CUT_FILES = ('welded-plate.dxf', 'pressure-strip.dxf')


def drawing_pdf(directory):
    directory.mkdir(parents=True, exist_ok=True)
    drawing = directory / (NAME + '-bracket.pdf')
    # Avoid timestamps in an otherwise unchanged offline viewer.
    env = dict(os.environ, SOURCE_DATE_EPOCH='0')
    with TemporaryDirectory() as tmp:
        pages = []
        for part in SHEETS:
            page = Path(tmp) / (part + '.pdf')
            subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', page,
                            SENSOR / 'fabrication' / (part + '.svg')], env=env, check=True)
            pages.append(page)
        subprocess.run(['pdfunite', *pages, drawing], env=env, check=True)

    return drawing


def build(directory):
    target = directory / (NAME + '-fabricator.zip')
    drawing = drawing_pdf(directory)
    root = target.stem + '/'
    with ZipFile(target, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        bundle.write(drawing, root + drawing.name)
        for name in CUT_FILES:
            bundle.write(SENSOR / 'fabrication' / name, root + 'Steel/' + name)
        bundle.write(SENSOR / 'view' / (NAME + '-bracket.glb'), root + 'Steel/Assembly.glb')
        bundle.write(SENSOR / 'images/compact-bracket.png', root + 'Steel/Bracket.png')
        bundle.write(SENSOR / 'vibration.md', root + 'Steel/Clamp notes.md')
        bench = root + 'Bench print only/'
        bundle.write(SENSOR / 'view' / (NAME + '-bracket-fit.glb'), bench + 'A1 mini assembly.glb')
        bundle.write(SENSOR / 'view' / (NAME + '-bracket-full.glb'), bench + 'H2S assembly.glb')
        bundle.write(SENSOR / 'view' / (NAME + '-a3-bracket.glb'), bench + 'A3 bench fit.glb')
        bundle.write(SENSOR / 'view' / (NAME + '-bracket-seat.glb'), bench + 'Thread section.glb')
        for source, name in bracket_parts():
            bundle.write(source, bench + name)
        bundle.write(SENSOR / 'src/bracket_fit.scad', bench + 'bracket_fit.scad')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    build(parser.parse_args().directory)
