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

OUT = h2s.OUT / 'plates'
BASE, LID = (90, 160), (250, 160)
CASES = {'01-B14': 'base-b14', '01-B16': 'base', '01-B16-four': 'base-four'}
BATTERY = '../../battery-holder/stl/battery-3-protected-two-part-'
# Source under sensor/stl, bed centre X/Y in mm, rotation about Z in degrees.
PLATES = {
    name: [('case/' + stem, *BASE, 0), ('case/lid', *LID, 0)]
    for name, stem in CASES.items()
}
for angle in (25, 15, 35):
    beam = 'solar/beam' if angle == 25 else f'solar/beam-{angle}'
    PLATES[f'02-Mount-{angle}'] = [
        ('solar/carrier', 114, 94, 90),
        ('solar/shoe', 270, 48, 0), ('solar/shoe', 270, 134, 0),
        (beam, 99, 248, 90), (beam, 241, 248, 90),
    ]
PLATES.update({
    '03-Frame-and-rails': [
        ('solar/p105-frame', 170, 160, 0),
        ('solar/p105-rail', 170, 36, -45), ('solar/p105-rail', 170, 284, -45),
    ],
    'B16-A2-pod': [
        ('a2-pod/a2-slide-body', 136, 160, 0), ('a2-pod/a2-slide-cap', 201, 137, 0),
        ('a2-pod/a2-slide-key', 189, 183, 0), ('a2-pod/a2-slide-key', 213, 183, 0),
    ],
    'B16-three-cell-holder': [(BATTERY + 'base', 125, 160, 0), (BATTERY + 'frame', 215, 160, 0)],
    'Track-and-ports': [
        ('fit-tests/track-test', 104, 160, 0), ('fit-tests/antenna-test', 151, 160, 0),
        ('case/port-test', 226, 160, 0),
    ],
    'Shoes-only': [('solar/shoe', 114, 160, 0), ('solar/shoe', 226, 160, 0)],
})


# The pod fits beside the P105 frame without entering the rail brims.
PLATES['03-B16-frame-and-pod'] = PLATES['03-Frame-and-rails'] + [
    ('a2-pod/a2-slide-body', 42, 160, 0), ('a2-pod/a2-slide-cap', 298, 184, 0),
    ('a2-pod/a2-slide-key', 286, 135, 0), ('a2-pod/a2-slide-key', 310, 135, 0),
]
KITS = {
    'MarikoNode-B14-H2S': ['01-B14', '02-Mount-25', '03-Frame-and-rails'],
    'MarikoNode-B16-H2S': ['01-B16', '02-Mount-25', '03-B16-frame-and-pod'],
}


def layout(name):
    """Place each copy independently. Reserve space for an 8 mm brim all round."""
    models = []
    for i, (stem, x, y, turn) in enumerate(PLATES[name], 1):
        source = h2s.STL / (stem + '.stl')
        model = h2s.on_bed(source)
        if turn:
            model.apply_transform(tm.transformations.rotation_matrix(np.deg2rad(turn), [0, 0, 1]))
        model.apply_translation([x, y, model.extents[2]/2] - model.bounds.mean(axis=0))
        assert abs(model.bounds[0, 2]) < 0.001
        assert np.all(model.bounds[0, :2] >= 10) and np.all(model.bounds[1, :2] <= [330, 310])
        models.append((Path(f'{i:02}-{source.name}'), model))
    for (a, m), (b, n) in combinations(models, 2):
        gap = np.maximum(m.bounds[0] - n.bounds[1], n.bounds[0] - m.bounds[1])
        assert gap[:2].max() >= 18, (a, b, gap)
    return models


def origin(i):
    # Studio arranges three H2S beds in two columns with 20% gutters.
    return (i % 2) * 408, -(i // 2) * 384, 0


def prepare(project, plates):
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
                if name in CASES and j == 0:
                    # Keep the lid's 154° bridge direction off the two bolt stops.
                    obj.insert(2, ET.Element('metadata', key='bridge_angle', value='0'))
                    obj.insert(2, ET.Element('metadata', key='top_shell_layers', value='90'))
                if name not in CASES and len(plates) > 1:
                    obj.insert(2, ET.Element('metadata', key='bridge_angle', value='0'))
                    obj.insert(2, ET.Element('metadata', key='bridge_speed', value='50,50,50'))
                transform = np.fromstring(item.get('transform'), sep=' ')
                transform[-3:] += origin(i)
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


def build(folder, name, profiles, check_only):
    work = folder / name
    work.mkdir(exist_ok=True)
    plates = {key: layout(key) for key in KITS.get(name, [name])}
    models = [pair for plate in plates.values() for pair in plate]
    assert len({file for file, _ in models}) == len(models)
    profile = 'compact-lid' if name in CASES or name in KITS else 'compact-shoe'
    if name == 'Track-and-ports':
        profile = 'compact-track-test'
    project = work / (name + '.3mf')
    if check_only:
        shutil.copyfile(OUT / project.name, project)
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
            h2s.check_logo_paths(work / 'plate_1.gcode', LID)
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
            OUT.mkdir(exist_ok=True)
            for name in projects:
                shutil.copyfile(folder / name / (name + '.3mf'), OUT / (name + '.3mf'))
            with (OUT / 'estimates.csv').open('w', newline='') as f:
                writer = csv.writer(f, lineterminator='\n')
                writer.writerow(['Project', 'Plate', 'Grams', 'Minutes'])
                writer.writerows(rows)


if __name__ == '__main__':
    main()
