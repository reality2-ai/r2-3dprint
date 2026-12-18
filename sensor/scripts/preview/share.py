"""Build the 73 mm web viewer and a separate CAD ZIP in a staging directory."""
import argparse
from base64 import b64encode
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
    replacements = {'base-b14': 'base-b14', 'base': 'compact', 'base-four': 'compact-four', 'port-test': 'compact-port-test'}
    yield from shared_parts()
    for part, name in replacements.items():
        yield SENSOR / 'stl/case' / (part + '.stl'), 'STL/' + part + '.stl'
        yield SENSOR / 'print/h2s/r16' / (name + '.3mf'), 'H2S ASA/' + name + '.3mf'
    for stem in ('lid', 'lid-body', 'lid-tree', 'logo-inlay', 'logo-root-fit'):
        name = stem + '.stl'
        yield SENSOR / 'stl/case' / name, 'STL/' + name
    project = 'compact-lid-two-colour.3mf'
    yield SENSOR / 'print/h2s/r16' / project, 'H2S ASA/' + project
    yield SENSOR / 'b14-inserts.md', 'b14-inserts.md'
    for name in ('b14-rj45-blank.stl', 'b14-usb-blank.stl', 'b14-usb-m8.stl', 'b14-wifi-blank.stl'):
        yield SENSOR / 'stl/case' / name, 'B14 inserts/' + name
    for name in ('b14-usbc-blanks.3mf', 'b14-inserts.3mf'):
        yield SENSOR / 'print/h2s/r16' / name, 'B14 inserts/' + name
    for key in ('body','cap','key'):
        part='a2-slide-'+key
        yield SENSOR / 'stl/a2-pod' / (part+'.stl'), 'A2 slide pod/STL/'+part+'.stl'
        yield SENSOR / 'print/h2s/r16' / (part+'.3mf'), 'A2 slide pod/H2S ASA/'+part+'.3mf'
    yield SENSOR / 'a2-slide.md', 'A2 slide pod/Read me.md'
    yield SENSOR / 'fabrication/a2-slide-seal-trial.dxf', 'A2 slide pod/a2-slide-seal-trial.dxf'
    for name in ('r16.md', 'a2-slide.md', 'bracket-fit.md', 'vibration-pod.md', 'fittings.md', 'fittings.csv'):
        yield SENSOR / name, name


def shared_parts():
    for source, target in bracket_parts():
        yield source, 'Bracket fit test/' + target
    yield HERE / 'printing.txt', 'Start here.txt'
    yield SENSOR / 'bom.md', 'bom.md'
    for file in sorted((SENSOR / 'print/h2s').iterdir()):
        if file.suffix in ('.3mf', '.json', '.csv'):
            yield file, 'H2S ASA/' + file.name
    for file in sorted((SENSOR / 'print/h2s/plates').iterdir()):
        if file.suffix in ('.3mf', '.csv', '.pdf'):
            yield file, 'H2S ASA/plates/' + file.name
    yield SENSOR / 'stl/solar/Print list.txt', 'STL/Solar/Print list.txt'
    yield SENSOR / 'view' / (NAME + '.glb'), NAME + '.glb'
    for picture in ('compact-rak','compact-rak-below'):
        yield SENSOR / 'images' / (picture+'.png'), 'RAK holder/images/'+picture+'.png'
    yield SENSOR / 'stl/rak-cage.stl', 'RAK holder/rak-cage.stl'
    yield SENSOR / 'print/rak-cage.3mf', 'RAK holder/rak-cage.3mf'
    for part in ('clamp','bracket','entries','rak','bracket-fit','bracket-seat','pg7','r16','r16-compare','pod','a2-pod','solar-gland','bracket-full','a2-slide','a2-slide-open'):
        file = NAME + '-' + part + '.glb'
        yield SENSOR / 'view' / file, file
    yield SENSOR / 'p105.md', 'P105 mounting.md'
    yield SENSOR / 'vibration.md', 'Fabrication/vibration.md'
    for folder, pattern, target in [
        ('stl/solar', '*.stl', 'STL/Solar'),
        ('stl/fit-tests', '*.stl', 'STL/Fit tests'),
        ('stl/solar/a1-mini', '*.stl', 'STL/Solar/A1 mini'),
        ('stl/fit-tests/a1-mini', '*.stl', 'STL/Fit tests/A1 mini'),
        ('print', 'compact*.3mf', 'Bambu Studio'),
    ]:
        for file in sorted((SENSOR / folder).glob(pattern)):
            yield file, target + '/' + file.name
    for pattern in ['sensor/src/*.scad', 'router-heltec/src/logo_inlay.scad',
                    'router-heltec/src/mariko_logo_vector.scad',
                    'router-heltec/src/router_heltec_case.scad',
                    'router-heltec/stl/router-heltec-logo-*.stl',
                    'battery-holder/stl/battery-3-protected-two-part-*.stl',
                    'battery-holder/src/two_part_cradle.scad']:
        for file in sorted(ROOT.glob(pattern)):
            yield file, file.relative_to(ROOT).as_posix()
    for name in ['welded-plate.dxf', 'bridge-plate.dxf', 'keeper-pin.svg', 'welded-bracket.svg', 'pressure-strip.dxf']:
        yield SENSOR / 'fabrication' / name, 'Fabrication/' + name
    for name in ['plate.stl', 'welded-plate.stl', 'gasket.stl', 'gasket-closed.stl']:
        yield SENSOR / 'stl/shared' / name, 'Reference/' + name


def load_study(bundle, prefix):
    """Include results without repository-only links and build instructions."""
    study = (SENSOR / 'strength.md').read_text().split('## Reproduce')[0]
    study = '\n'.join(line for line in study.splitlines()
                      if not line.startswith(('[Assembly notes]', '![')))
    bundle.writestr(prefix + 'Load study.md', study.strip() + '\n')


def holder_guide(bundle,prefix,offline=False):
    text = (SENSOR/'rak-cage.md').read_text().split('From the repository root')[0]
    text = text.replace('(print/h2s/', '(../H2S%20ASA/')
    if not offline:
        text = '\n'.join(line for line in text.splitlines() if not line.startswith('[Inspect the holder]'))
    for old,new in [('(view/','(../'),('(src/','(../sensor/src/'),('(print/','('),('(stl/','(')]:
        text = text.replace(old,new)
    bundle.writestr(prefix+'RAK holder/Read me.md', text.strip()+'\n')


def offline_bundle(destination):
    """Rebuild the companion archive without putting the offline HTML in the CAD ZIP."""
    with ZipFile(destination, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        prefix = NAME + '-review/'
        load_study(bundle, prefix)
        holder_guide(bundle,prefix,offline=True)
        for source, target in parts():
            if target == 'Start here.txt':
                guide = ("Open MarikoNode-73.html in a WebGL 2 browser after extraction.\n"
                         "Joints shows the trial pieces. Facing the bridge, Left slopes towards USB-C,\n"
                         "Right towards the antennas. Use GLB to save the chosen pose.\n\n")
                bundle.writestr(prefix + target, guide + source.read_text())
            else:
                bundle.write(source, prefix + target)
        bundle.write(SENSOR / 'view' / (NAME + '.html'), prefix + NAME + '.html')
        for file in sorted((SENSOR / 'images').glob('compact-*.png')):
            bundle.write(file, prefix + 'Previews/' + file.stem[8:].title() + '.png')


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    page = (SENSOR / 'view' / (NAME + '.html')).read_text()
    archive = output / ARCHIVE
    with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        load_study(bundle, archive.stem + '/')
        holder_guide(bundle,archive.stem + '/')
        for source, target in parts():
            bundle.write(source, archive.stem + '/' + target)
    size = f'{archive.stat().st_size / 1e6:.1f} MB'
    # Keep the offline viewer and its angle-specific GLB download independent.
    style = """
header{flex-wrap:wrap;padding:12px 16px;gap:10px}
nav{order:3;width:100%;overflow:auto}
nav button{flex:auto;justify-content:center;padding:9px;font-size:13px}
.downloads{display:flex;align-items:center;gap:8px}
.downloads a{white-space:nowrap}
#cad{background:#116758;color:white;border-color:#116758}
#cad:hover{background:#0a5147}
#cad span{font-weight:400;opacity:.9}
details{max-height:calc(100% - 24px);overflow:auto;z-index:2}
nav:empty{display:none}
#msg{top:auto;bottom:6%;width:max-content;max-width:90%;transform:translateX(-50%);background:white;padding:10px;border-radius:8px}
#download:not([href]){display:none}
main:has(#msg) .tools,main:has(#msg) details,main:has(#msg) #hint{display:none}
@media(max-width:580px){
  header{padding:10px;gap:8px}
  #cad span{display:none}
  nav button{padding:7px 5px;font-size:12px}
  .downloads a{padding:8px}
}
"""
    sheet = b64encode((SENSOR / 'bom.md').read_bytes()).decode()
    bom_link = (f'<a id="bom" href="data:text/markdown;base64,{sheet}" download="MarikoNode-73-BOM.md" '
                'title="Bill of materials and print quantities (Markdown)">BOM ↓</a>')
    fittings = b64encode((SENSOR / 'fittings.csv').read_bytes()).decode()
    bom_link += (f'<a id="fittings" href="data:text/csv;charset=utf-8;base64,{fittings}" '
                 'download="MarikoNode-73-fittings.csv" title="Loose fittings and wires for one or two units">Fittings ↓</a>')
    link = (f'<a id="cad" href="{ARCHIVE}" download title="R16 H2S ASA projects, OpenSCAD, STL, DXF and GLB">'
            f'Download CAD <span>· R16 · H2S + STL · {size}</span> ↓</a>')
    edits = [
        ('</style>', style + '</style>'),
        ('<a id="download"', '<div class="downloads"><a id="download"'),
        ('Download GLB ↓</a></header>', 'GLB ↓</a>' + bom_link + link + '</div></header>'),
        ('3D preview needs WebGL 2. Use Download GLB to open the model in a 3D viewer.',
         'Interactive view needs WebGL 2. Download CAD to open the model locally.'),
    ]
    for marker, replacement in edits:
        if page.count(marker) != 1:
            raise ValueError('Unexpected viewer template at ' + marker)
        page = page.replace(marker, replacement)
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
