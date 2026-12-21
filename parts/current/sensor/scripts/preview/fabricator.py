"""Package the welded bracket drawing and the separate printable fit kit."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from share import NAME, SENSOR, bracket_parts


def build(directory):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / (NAME + '-fabricator.zip')
    drawing = directory / (NAME + '-bracket.pdf')
    with TemporaryDirectory() as tmp:
        pages = []
        for part in ('welded-bracket', 'keeper-pin'):
            page = Path(tmp) / (part + '.pdf')
            subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', page,
                            SENSOR / 'fabrication' / (part + '.svg')], check=True)
            pages.append(page)
        subprocess.run(['pdfunite', *pages, drawing], check=True)

    root = target.stem + '/'
    with ZipFile(target, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        bundle.write(drawing, root + drawing.name)
        for name in ('welded-plate.dxf', 'pressure-strip.dxf'):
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
