"""Build the 73 mm web viewer and a separate CAD ZIP in a staging directory."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
SENSOR = HERE.parents[1]
ROOT = SENSOR.parent
NAME = 'MarikoNode-73'
ARCHIVE = NAME + '-CAD.zip'


def bracket_parts():
    yield SENSOR / 'bracket-fit.md', 'Read me.md'
    for name in ('thread-trial.3mf', 'bracket-16.3mf'):
        yield SENSOR / 'print/bracket-fit/h2s' / name, 'H2S ASA/' + name
        yield SENSOR / 'print/bracket-fit/a1' / name, 'A1 PETG/' + name
    for folder, ext, target in [('stl', 'stl', 'STL'), ('print', '3mf', 'Bambu Studio')]:
        for file in sorted((SENSOR / folder / 'bracket-fit').glob('*.' + ext)):
            yield file, target + '/' + file.name


def bracket_bundle(destination):
    with ZipFile(destination, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        prefix = NAME + '-bracket-fit/'
        for source, target in bracket_parts():
            bundle.write(source, prefix + target)
        bundle.write(SENSOR / 'src/bracket_fit.scad', prefix + 'bracket_fit.scad')


def parts():
    yield from shared_parts()
    for name in ('MarikoNode-H2S.3mf','MarikoNode-A1.3mf','MarikoNode-A1-mini.3mf','MarikoNode-STLs.zip','MarikoNode-3MFs.zip'):
        yield ROOT.parents[1] / 'sensor' / name, name
    yield ROOT.parents[1] / 'README.md', 'Plate guide.md'
    yield SENSOR / 'keyed/upgrades/B12-B14-USB-holder-H2S.3mf', 'B12-B14-USB-holder-H2S.3mf'
    yield SENSOR / 'keyed/upgrades/Flush-tree-fit-H2S.3mf', 'Flush-tree-fit-H2S.3mf'
    for board in ('B14','B16'):
        yield SENSOR / f'keyed/Keyed-{board}.glb', f'Keyed-{board}.glb'
    for part in ('B14','B16','antenna-clip','cable-clip'):
        yield SENSOR / 'keyed/stl' / (part+'.stl'), 'STL/' + part+'.stl'
    for part in ('quick-release/stl/lid','quick-release/clip-test/ribbed',
                 'integral/stl/front-inlay','stl/case/gasket-joiner'):
        yield SENSOR / (part+'.stl'), 'STL/' + Path(part).name + '.stl'
    for name in ('README.md','loads.md','Tree-solar.html'):
        yield SENSOR / 'tree-solar' / name, 'Solar/' + name
    for key in ('shell','floor'):
        part = 'a3-' + key + '.stl'
        yield SENSOR / 'stl/a3-pod' / part, 'A3 bench fit/STL/' + part
    for name in ('a3.md', 'bracket-fit.md', 'vibration-pod.md', 'fittings.md', 'fittings.csv'):
        yield SENSOR / name, name


def shared_parts():
    for source, target in bracket_parts():
        yield source, 'Bracket fit test/' + target
    yield HERE / 'printing.txt', 'Start here.txt'
    for file in sorted((SENSOR / 'print/h2s').iterdir()):
        if file.suffix in ('.3mf', '.json', '.csv'):
            yield file, 'H2S ASA/' + file.name
    for file in sorted((SENSOR / 'print/h2s/plates').iterdir()):
        if file.suffix in ('.3mf', '.csv', '.pdf', '.png'):
            yield file, 'H2S ASA/plates/' + file.name
    yield SENSOR / 'view' / (NAME + '.glb'), NAME + '.glb'
    for picture in ('compact-rak','compact-rak-below'):
        yield SENSOR / 'images' / (picture+'.png'), 'RAK holder/images/'+picture+'.png'
    yield SENSOR / 'stl/rak-cage.stl', 'RAK holder/rak-cage.stl'
    for name in ('rak-cage.3mf','compact-track-test.3mf'):
        yield SENSOR / 'print/a1' / name, 'A1 PETG/' + name
    yield SENSOR / 'print/rak-cage.3mf', 'RAK holder/rak-cage.3mf'
    for part in ('rak','bracket-fit','bracket-seat','a3-bracket','bracket-full','a3-pod','a3-open'):
        file = NAME + '-' + part + '.glb'
        yield SENSOR / 'view' / file, file
    yield SENSOR / 'vibration.md', 'Fabrication/vibration.md'
    for pattern in ['sensor/src/*.scad', 'router-heltec/src/logo_inlay.scad',
                    'router-heltec/src/mariko_logo_vector.scad',
                    'router-heltec/src/router_heltec_case.scad',
                    'router-heltec/stl/router-heltec-logo-*.stl',
                    'sensor/test/gasket-joiner.scad',
                    'battery-holder/stl/battery-[23]-protected-two-part-*.stl',
                    'battery-holder/src/usb_ph4.scad',
                    'battery-holder/src/two_part_cradle.scad']:
        for file in sorted(ROOT.glob(pattern)):
            yield file, file.relative_to(ROOT).as_posix()
    for name in ['welded-plate.dxf', 'bridge-plate.dxf', 'overview.svg', 'keeper-pin.svg', 'welded-bracket.svg', 'keeper-fit.svg', 'pressure-strip.dxf']:
        yield SENSOR / 'fabrication' / name, 'Fabrication/' + name
    for name in ['plate.stl', 'welded-plate.stl', 'gasket.stl', 'gasket-closed.stl']:
        yield SENSOR / 'stl/shared' / name, 'Reference/' + name


def holder_guide(bundle,prefix,offline=False):
    text = (SENSOR/'rak-cage.md').read_text().split('From the repository root')[0]
    text = text.replace('(print/h2s/', '(../H2S%20ASA/').replace('(print/a1/','(../A1%20PETG/')
    if not offline:
        text = '\n'.join(line for line in text.splitlines() if not line.startswith('[Inspect the holder]'))
    for old,new in [('(view/','(../'),('(src/','(../sensor/src/'),('(print/','('),('(stl/','(')]:
        text = text.replace(old,new)
    bundle.writestr(prefix+'RAK holder/Read me.md', text.strip()+'\n')


def offline_bundle(destination):
    """Rebuild the companion archive without putting the offline HTML in the CAD ZIP."""
    with ZipFile(destination, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        prefix = NAME + '-review/'
        holder_guide(bundle,prefix,offline=True)
        for source, target in parts():
            if target == 'Start here.txt':
                guide = ("Open MarikoNode-73.html in a WebGL 2 browser after extraction.\n"
                         "Facing the bridge, Left slopes towards USB-C,\n"
                         "Right towards the antennas.\n\n")
                bundle.writestr(prefix + target, guide + source.read_text())
            else:
                bundle.write(source, prefix + target)
        bundle.write(SENSOR / 'view' / (NAME + '.html'), prefix + NAME + '.html')
        for file in sorted((SENSOR / 'images').glob('compact-rak*.png')):
            bundle.write(file, prefix + 'Previews/' + file.stem[8:].title() + '.png')


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    page = (SENSOR / 'view' / (NAME + '.html')).read_text()
    archive = output / ARCHIVE
    with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        holder_guide(bundle,archive.stem + '/')
        for source, target in parts():
            bundle.write(source, archive.stem + '/' + target)
    (output / 'index.html').write_text(page)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--offline', type=Path, help='Also write a review archive with viewer and previews')
    parser.add_argument('--bracket', type=Path, help='Also write a bench kit archive')
    args = parser.parse_args()
    if args.bracket:
        bracket_bundle(args.bracket)
    build(args.output)
    if args.offline:
        offline_bundle(args.offline)
