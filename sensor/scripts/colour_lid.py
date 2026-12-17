"""Build the face-down, one-change MarikoNode 73 lid with Bambu Studio."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import trimesh as tm

import h2s

STL = h2s.COMPACT_STL / 'r16'
PROJECT = h2s.OUT / 'r16/compact-lid-two-colour.3mf'
PARTS = ('tree', 'body')
GREEN = '#107853'


def model(piece):
    return f'compact-lid-{piece}.stl'


def check_meshes(folder):
    tree, body = [tm.load_mesh(folder / model(p)) for p in PARTS]
    original = tm.load_mesh(h2s.COMPACT_STL / 'compact-lid.stl')
    assert all(m.is_volume and m.body_count == 1 for m in (tree, body))
    np.testing.assert_allclose(body.bounds, original.bounds, atol=.001)
    np.testing.assert_allclose(tree.bounds[:, 2], [0, .2], atol=.001)
    h2s.clear(body, tree, 'tree vs lid')
    # Original 0.8 mm recess must be filled exactly, including the 0.6 mm
    # backfill now printed with the lid. Also checks orientation and XY.
    fill = tree.copy().apply_scale([1, 1, 4])
    # The released binary STL has rounded XY coordinates on the tree.
    assert abs(tm.boolean.intersection([original, fill]).volume) < .02
    assert abs(body.volume + tree.volume - original.volume - fill.volume) < .1


def assemble(source, output):
    # The CLI gives each STL a separate object and plate placement.
    # Preserve Studio's own component transforms, but place both volumes
    # in one printable object so moving the lid cannot separate the logo.
    with ZipFile(source) as archive:
        files = {n: archive.read(n) for n in archive.namelist()}
    path = '3D/3dmodel.model'
    ET.register_namespace('', 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02')
    ET.register_namespace('p', 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06')
    root = ET.fromstring(files[path])
    root.set('xmlns:BambuStudio', 'http://schemas.bambulab.com/package/2021')
    resources = root.find('{*}resources')
    tree, lid = resources
    build = root.find('{*}build')
    for item in build:
        matrix = np.fromstring(item.get('transform'), sep=' ').reshape(4, 3)
        np.testing.assert_allclose(matrix, np.eye(4, 3), atol=.0001)
    tree.find('{*}components').append(lid.find('.//{*}component'))
    resources.remove(lid)
    build.remove(build[1])
    files[path] = ET.tostring(root, encoding='utf-8', xml_declaration=True)

    path = 'Metadata/model_settings.config'
    settings = ET.fromstring(files[path])
    green, white = settings.findall('object')
    for obj, piece in zip((green, white), PARTS):
        part = obj.find('part')
        assert part.find('metadata[@key="name"]').get('value') == model(piece)
        part.insert(1, obj.find('metadata[@key="extruder"]'))
    green.append(white.find('part'))
    green.find('metadata[@key="name"]').set('value', 'Mariko 73 - two-colour lid')
    faces = sum(int(m.get('face_count')) for m in green.iter('mesh_stat'))
    green.find('metadata[@face_count]').set('face_count', str(faces))
    settings.remove(white)
    files[path] = ET.tostring(settings, encoding='utf-8', xml_declaration=True)

    path = 'Metadata/project_settings.config'
    config = json.loads(files[path])
    config['first_layer_print_sequence'] = ['1', '2']
    files[path] = json.dumps(config, indent=4).encode()
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)


def generate(folder, cmd):
    profiles = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    machine, white, process = h2s.settings(
        Path(profiles.strip()) / 'files/share/BambuStudio/profiles/BBL', 'compact-lid'
    )
    green = dict(white, filament_colour=[GREEN])
    for name, data in dict(machine=machine, process=process, green=green, white=white).items():
        (folder / (name + '.json')).write_text(json.dumps(data))
    raw = folder / 'raw'
    raw.mkdir()
    for piece in PARTS:
        stl = raw / model(piece)
        subprocess.run([os.getenv('OPENSCAD', 'openscad'), '--hardwarnings', '--export-format',
                        'binstl', '-o', stl, '-D', f'part="lid-{piece}"',
                        h2s.ROOT / 'src/compact.scad'], check=True)
        # Use the same translation for both volumes, including the asymmetric tree.
        tm.load_mesh(stl).apply_translation([170, 160, 0]).export(folder / stl.name)
    check_meshes(raw)
    subprocess.run(cmd + ['--load-settings', f'{folder}/machine.json;{folder}/process.json',
                         '--load-filaments', f'{folder}/green.json;{folder}/white.json',
                         '--load-filament-ids', '1,2', '--export-3mf', 'parts.3mf',
                         *[folder / model(p) for p in PARTS]], cwd=folder, check=True)
    assemble(folder / 'parts.3mf', folder / PROJECT.name)


def validate(folder, cmd):
    project = folder / PROJECT.name
    with ZipFile(project) as archive:
        assert archive.testzip() is None
        config = json.loads(archive.read('Metadata/project_settings.config'))
        assert config['printer_settings_id'] == h2s.MACHINE
        assert config['filament_colour'] == [GREEN, '#FFFFFF']
        assert config['filament_type'] == ['ASA', 'ASA']
        assert config['initial_layer_print_height'] == config['layer_height'] == '0.2'
        assert config['first_layer_print_sequence'] == ['1', '2']
        settings = ET.fromstring(archive.read('Metadata/model_settings.config'))
        assert [e.get('value') for e in settings.findall('object/part/metadata[@key="extruder"]')] == ['1', '2']
    subprocess.run(cmd + ['--slice', '0', project], cwd=folder, check=True)
    result = json.loads((folder / 'result.json').read_text())
    assert result['return_code'] == 0
    plate, = result['sliced_plates']
    assert not plate['warning_message'] and len(plate['objects']) == 1
    assert not any('Support' in key for key in plate['feature_type_times'])
    assert plate['filament_change_times'] == 1
    z, tools = 0, []
    with (folder / 'plate_1.gcode').open() as lines:
        for line in lines:
            if line.startswith('; Z_HEIGHT:'):
                z = float(line.split()[2])
            if line.strip() in ('T0', 'T1'):
                tools.append((line.strip(), z))
    assert tools == [('T0', 0), ('T1', .2)], tools
    print('Minutes', round(plate['total_predication'] / 60),
          'grams by colour', [round(f['total_used_g'], 2) for f in plate['filaments']], tools)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    with TemporaryDirectory(dir=Path.home()) as tmp:
        folder = Path(tmp)
        (folder / 'config').mkdir()
        cmd = ['flatpak', 'run', h2s.APP, '--datadir', folder / 'config',
               '--orient', '0', '--arrange', '0', '--outputdir', folder]
        if args.check_only:
            check_meshes(STL)
            shutil.copyfile(PROJECT, folder / PROJECT.name)
        else:
            generate(folder, cmd)
        validate(folder, cmd)
        if not args.check_only:
            STL.mkdir(parents=True, exist_ok=True)
            PROJECT.parent.mkdir(parents=True, exist_ok=True)
            for piece in PARTS:
                shutil.copyfile(folder / 'raw' / model(piece), STL / model(piece))
            shutil.copyfile(folder / PROJECT.name, PROJECT)


if __name__ == '__main__':
    main()
