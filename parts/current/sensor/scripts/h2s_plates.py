"""Group the checked 73 mm STLs into single-spool H2S projects and re-slice each one."""
import argparse
import csv
from copy import deepcopy
import json
from itertools import combinations
from pathlib import Path
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import trimesh as tm

import h2s
from build import battery_stem

OUT = h2s.LEGACY / 'plates'


def project_path(name):
    folder = h2s.OUT / 'plates' if name in ('B14-two-cell-holder','B16-three-cell-holder') else OUT
    return folder / (name + '.3mf')


BASE, LID = (90, 160), (250, 160)
CASES = {
    f'01-{board}{suffix}': (base, 'lid' + suffix)
    for suffix in ('', '-outline')
    for board, base in [('B14', 'base-b14'), ('B16', 'base')]
}
CASES['01-B16-four'] = ('base-four', 'lid')


def battery_parts(cells, x, y):
    return [(battery_stem(cells,'base'), x, y-58, 0), (battery_stem(cells,'frame'), x, y+62, 90),
            ('case/gasket-joiner', x-12, y, 0), ('case/gasket-joiner', x+12, y, 0)]



# Source under sensor/stl, bed centre X/Y in mm, rotation about Z in degrees.
PLATES = {
    name: [('case/' + stem, *BASE, 0), ('case/' + lid, *LID, 0)]
    for name, (stem, lid) in CASES.items()
}
for angle in (25, 15, 45):
    beam = 'solar/beam' if angle == 25 else f'solar/beam-{angle}'
    PLATES[f'02-Mount-{angle}'] = [
        ('solar/carrier', 114, 94, 90),
        ('solar/shoe', 270, 48, 0), ('solar/shoe', 270, 134, 0),
        (beam, 86 if angle==45 else 99, 248, 90), (beam, 254 if angle==45 else 241, 248, 90),
    ]
PLATES.update({
    '03-Frame-and-rails': [
        ('solar/p105-frame', 170, 160, 0),
        ('solar/p105-rail', 170, 36, -45), ('solar/p105-rail', 170, 284, -45),
    ],
    'B14-two-cell-holder': battery_parts(2, 170, 156),
    'B16-three-cell-holder': battery_parts(3, 170, 156),
    'Track-and-ports': [
        ('fit-tests/track-test', 104, 160, 0), ('fit-tests/antenna-test', 151, 160, 0),
        ('case/port-test', 226, 160, 0),
    ],
    'Shoes-only': [('solar/shoe', 114, 160, 0), ('solar/shoe', 226, 160, 0)],
    'P105-rail-fit': [('fit-tests/p105-rail-fit', 170, 160, 0)],
    'P105-rails-only': [('solar/p105-rail', 170, y, -45) for y in (125, 195)],
})


# Keep the long panel rails clear of the holder brims. The two
# flat tube joiners sit between the base and the inverted contact frame.
for board, cells in [('B14', 2), ('B16', 3)]:
    key = f'03-{board}-frame-and-holder'
    PLATES[key] = [
        ('solar/p105-frame', 161, 160, 0),
        ('solar/p105-rail', 170, 30, -45), ('solar/p105-rail', 170, 290, -45),
        *battery_parts(cells, 296, 156),
    ]
KITS = {
    f'MarikoNode-{board}-H2S{suffix}': [f'01-{board}{suffix}', '02-Mount-25', f'03-{board}-frame-and-holder']
    for suffix in ('', '-outline')
    for board in ('B14', 'B16')
}


def layout(name, *, bed=(340, 320), margin=10, clearance=18):
    """Place each copy independently. Set margins and spacing for the chosen brim."""
    models = []
    for i, (stem, x, y, turn) in enumerate(PLATES[name], 1):
        source = h2s.STL / (stem + '.stl')
        model = h2s.on_bed(source)
        if turn:
            model.apply_transform(tm.transformations.rotation_matrix(np.deg2rad(turn), [0, 0, 1]))
        model.apply_translation([x, y, model.extents[2]/2] - model.bounds.mean(axis=0))
        assert abs(model.bounds[0, 2]) < 0.001
        assert np.all(model.bounds[0, :2] >= margin) and np.all(model.bounds[1, :2] <= np.subtract(bed, margin)), (name, stem, model.bounds)
        models.append((Path(f'{i:02}-{source.name}'), model))
    for (a, m), (b, n) in combinations(models, 2):
        gap = np.maximum(m.bounds[0] - n.bounds[1], n.bounds[0] - m.bounds[1])
        assert gap[:2].max() >= clearance, (a, b, gap)
    return models


def origin(i, columns=2, bed=(340, 320)):
    # Studio uses a grid of beds with 20% gutters.
    return (i % columns) * 1.2 * bed[0], -(i // columns) * 1.2 * bed[1], 0


def prepare(project, plates, *, columns=2, settings_for=None, bed=(340, 320)):
    """Studio exports one bed. Give each group its own plate, preserving all mesh origins."""
    ET.register_namespace('', 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02')
    ET.register_namespace('p', 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06')
    ET.register_namespace('BambuStudio', 'http://schemas.bambulab.com/package/2021')
    temp = project.with_suffix('.tmp')
    with ZipFile(project) as src, ZipFile(temp, 'w', ZIP_DEFLATED) as dst:
        model = ET.fromstring(src.read('3D/3dmodel.model'))
        config = ET.fromstring(src.read('Metadata/model_settings.config'))
        sequence = json.loads(src.read('Metadata/filament_sequence.json'))['plate_1']
        template = config.find('plate')
        config.remove(template)
        objects = {o.get('id'): o for o in config.findall('object')}
        items = iter(model.findall('.//{*}item'))
        for i, (name, models) in enumerate(plates.items()):
            plate = deepcopy(template)
            plate.find("metadata[@key='plater_id']").set('value', str(i+1))
            plate.find("metadata[@key='plater_name']").set('value', name)
            for j, (file, _) in enumerate(models):
                item = next(items)
                oid = item.get('objectid')
                obj = objects[oid]
                assert obj.find("metadata[@key='name']").get('value') == file.name
                if settings_for is not None:
                    for key, value in settings_for(file).items():
                        obj.insert(2, ET.Element('metadata', key=key, value=value))
                elif name in CASES and j == 0:
                    # Keep the lid's bridge direction off the two bolt stops.
                    obj.insert(2, ET.Element('metadata', key='bridge_angle', value='0'))
                    obj.insert(2, ET.Element('metadata', key='top_shell_layers', value='90'))
                if settings_for is None and name not in CASES and len(plates) > 1:
                    obj.insert(2, ET.Element('metadata', key='bridge_angle', value='0'))
                    obj.insert(2, ET.Element('metadata', key='bridge_speed', value='50,50,50'))
                transform = np.fromstring(item.get('transform'), sep=' ')
                transform[-3:] += origin(i, columns, bed)
                item.set('transform', ' '.join(map(str, transform)))
                inst = ET.SubElement(plate, 'model_instance')
                for key, value in [('object_id', oid), ('instance_id', '0'), ('identify_id', oid)]:
                    ET.SubElement(inst, 'metadata', key=key, value=value)
            config.insert(-1, plate)
        assert next(items, None) is None
        for entry in src.namelist():
            if entry == 'Metadata/model_settings.config':
                data = ET.tostring(config, encoding='utf-8', xml_declaration=True)
            elif entry == '3D/3dmodel.model':
                data = ET.tostring(model, encoding='utf-8', xml_declaration=True)
            elif entry == 'Metadata/filament_sequence.json':
                data = json.dumps({f'plate_{i+1}': sequence for i in range(len(plates))})
            else:
                data = src.read(entry)
            dst.writestr(entry, data)
    temp.replace(project)


def check_usb_pocket(gcode, key):
    """Cut across the two-cell base at X=46, through both USB jaws."""
    for stem, cx, cy, angle in PLATES[key]:
        if not stem.endswith('-protected-two-part-usb-base'):
            continue
        assert angle == 0
        rows = {}
        for z, kind, x, y, u, v in h2s.extrusions(gcode, .2, 15.2):
            if kind != 'Outer wall' or not min(x,u) <= cx+16 < max(x,u):
                continue
            offset = y + (v-y)*(cx+16-x)/(u-x) - cy
            if offset < -16.45:
                rows.setdefault(z, []).append(offset)
        # Deck, two separate arms, grip rib and the two returned lips.
        assert all(min(rows[i/5]) < -24.5 for i in range(1,76)), key
        for height in (4, 8, 11, 13, 14.4):
            outer, inner = sorted(rows[height])[1:3]
            assert len(rows[height]) == 4 and outer < -22 and inner > -20, key
        assert sorted(rows[13])[1] > -23.5, key
        assert sorted(rows[14.4])[2] < -19, key


def check_copper_exits(gcode, key):
    """Probe both edges of both bars on the upside-down 73.8 mm frame."""
    for stem, cx, cy, angle in PLATES[key]:
        if not stem.endswith('-protected-two-part-frame'):
            continue
        assert angle == 90
        cells = int(Path(stem).name.split('-')[1])
        # Cut the extrusion paths through the middle of each 1.2 mm side rail.
        half = 10*cells + .75 - .6
        rows = {}
        for z, _, x0, y0, x1, y1 in h2s.extrusions(gcode, 4.6, 10.8):
            for side in (-1, 1):
                x = cx + side*half
                if min(x0, x1) <= x < max(x0, x1):
                    y = y0 + (y1-y0)*(x-x0)/(x1-x0) - cy
                    if 29 < abs(y) < 38:
                        rows.setdefault((z,side,y > 0), []).append(abs(y))
        # The 2.1 mm openings span 32.8 to 34.9 mm from the plate object
        # centre. The contact bar and side rail must both still be present.
        assert len(rows) == 32*4, (key, len(rows))
        for section, paths in rows.items():
            assert any(34.9 < y < 37 for y in paths), (key, section)
            assert any(32 < y < 32.8 for y in paths), (key, section)
            assert all(y < 32.8 or y > 34.9 for y in paths), (key, section)


def check_joiners(gcode, key):
    """Each 1 mm flat insert should have a continuous body through five ASA layers."""
    centres = [(x, y) for stem, x, y, _ in PLATES[key] if stem == 'case/gasket-joiner']
    assert len(centres) == 2
    paths = list(h2s.extrusions(gcode, .2, 1.2))
    for cx, cy in centres:
        layers = {}
        for z, kind, u, v, x, y in paths:
            if 'Brim' in kind or abs((u+x)/2-cx) > 1.3 or abs((v+y)/2-cy) > 6.1:
                continue
            layers.setdefault(z, []).extend([(u, v), (x, y)])
        assert set(layers) == {.2, .4, .6, .8, 1.0}, (gcode, cx, layers.keys())
        for z, points in layers.items():
            width, length = np.ptp(points, axis=0)
            assert width > 1 and length > 9, (gcode, cx, z, width, length)


def build(folder, name, profiles, check_only, *, profile_override=None):
    work = folder / name
    work.mkdir(exist_ok=True)
    plates = {key: layout(key) for key in KITS.get(name, [name])}
    models = [pair for plate in plates.values() for pair in plate]
    assert len({file for file, _ in models}) == len(models)
    first = next(iter(plates))
    profile = 'compact-' + CASES[first][1] if first in CASES else 'compact-shoe'
    if name == 'Track-and-ports':
        profile = 'compact-track-test'
    profile = profile_override or profile
    project = work / (name + '.3mf')
    if check_only:
        shutil.copyfile(project_path(name), project)
    else:
        h2s.export_project(work, profiles, name, profile, models)
        if name in CASES or name in KITS:
            prepare(project, plates)
    for i, group in enumerate(plates.values()):
        for _, mesh in group:
            mesh.apply_translation(origin(i))
    h2s.verify_models(project, profiles, profile, models)
    h2s.slice_project(work, name)
    result = json.loads((work / 'result.json').read_text())
    assert result['return_code'] == 0, result['error_string']
    rows = []
    for i, ((key, group), plate) in enumerate(zip(plates.items(), result['sliced_plates'], strict=True), 1):
        assert plate['id'] == i and plate['filament_change_times'] == 0
        row = h2s.plate_estimate(plate, key, [file.name for file, _ in group])
        if key in CASES:
            h2s.check_stop_paths(work / 'plate_1.gcode', BASE)
            h2s.check_logo_paths(work / 'plate_1.gcode', LID, outline=profile in ('compact-lid-outline', 'keyed-outline'))
        if any(stem == 'case/gasket-joiner' for stem, *_ in PLATES[key]):
            check_joiners(work / f'plate_{i}.gcode', key)
            check_usb_pocket(work / f'plate_{i}.gcode', key)
            check_copper_exits(work / f'plate_{i}.gcode', key)
        if key == 'Track-and-ports':
            h2s.check_track_bridges(work / 'plate_1.gcode', [PLATES[key][0][1:3]])
        print(name, *row, flush=True)
        rows.append((name, *row))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    loc = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(loc.strip()) / 'files/share/BambuStudio/profiles/BBL'
    with tempfile.TemporaryDirectory(dir=Path.home() / '.cache') as tmp:
        folder = Path(tmp)
        projects = [*KITS, *PLATES]
        rows = [row for name in projects for row in build(folder, name, profiles, args.check_only)]
        if not args.check_only:
            OUT.mkdir(parents=True, exist_ok=True)
            (h2s.OUT / 'plates').mkdir(parents=True, exist_ok=True)
            for name in projects:
                shutil.copyfile(folder / name / (name + '.3mf'), project_path(name))
            with (OUT / 'estimates.csv').open('w', newline='') as f:
                writer = csv.writer(f, lineterminator='\n')
                writer.writerow(['Project', 'Plate', 'Grams', 'Minutes'])
                writer.writerows(rows)


if __name__ == '__main__':
    main()
