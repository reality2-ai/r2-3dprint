"""Build and slice MarikoNode H2S projects with Bambu Studio's own machine templates."""

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import compact
import manifold3d as md
import numpy as np
import p105
import trimesh as tm
from build import BEAMS, STL, ROOT, beam_mesh, clear, corners, cylinder, filled

OUT = ROOT / 'print/h2s'
LEGACY = ROOT.parents[1] / 'archive/sensor/bolted/print/h2s'
MACHINE = 'Bambu Lab H2S 0.4 nozzle'
FILAMENT = 'Generic ASA @BBL H2S 0.4 nozzle'
PROCESS = '0.20mm Standard @BBL H2S'
PLATE = 'Textured PEI Plate'
APP = 'com.bambulab.BambuStudio'
# Leave space for independent 8 mm brims. The taller track uses a separate profile.
TRIALS = {
    'receiver-test': (82, 185),
    'key-test': (82, 133),
    'joint-shoe': (131, 185),
    'joint-deck': (131, 133),
    'joint-foot': (131, 86),
    'seat-test': (226, 142),
    'port-test': (183, 222),
    'antenna-test': (260, 217),
    'gland-test': (226, 63),
}
FIT = 'fit-plate'
B14 = 'b14-inserts'
B14_USB = 'b14-usbc-blanks'
# Optional B14 conversion set, built separately by b14_inserts.py.
B14_PARTS = {'b14-rj45-blank': (124,160), 'b14-usb-blank': (172,160), 'b14-usb-m8': (216,160),
             'b14-wifi-blank': (84,160)}


B14_PLATES = {
    B14: B14_PARTS,
    B14_USB: {'b14-rj45-blank': (150,160), 'b14-wifi-blank': (190,160)},
}


def preset(folder, name):
    data = json.loads((folder / (name + '.json')).read_text())
    result = {}
    if 'inherits' in data:
        result.update(preset(folder, data.pop('inherits')))
    for template in data.pop('include', []):
        result.update(preset(folder, template))
    result.update(data)
    return result


def settings(profiles, part):
    machine = preset(profiles / 'machine', MACHINE)
    machine['curr_bed_type'] = PLATE
    filament = preset(profiles / 'filament', FILAMENT)
    process = preset(profiles / 'process', PROCESS)
    # H2S presets store values for the standard, high flow and E3D hotends.
    filament.update(
        filament_colour=['#FFFFFF'],
        filament_density=['1.02'],
        nozzle_temperature=['255'] * 3,
        nozzle_temperature_initial_layer=['260'] * 3,
        filament_max_volumetric_speed=['9'] * 3,
        fan_min_speed=['0'],
        fan_max_speed=['0'],
        additional_cooling_fan_speed=['0'],
        overhang_fan_speed=['25'],
    )
    base = part in (
        'compact',
        'compact-four',
        'base-b14',
        'compact-track-test',
        'rak-cage',
    )
    logo = part.startswith('logo-')
    process.update(
        curr_bed_type=PLATE,
        wall_generator='arachne',
        wall_loops='5',
        top_shell_layers='90' if base else '6',
        bottom_shell_layers='6',
        sparse_infill_pattern='gyroid',
        sparse_infill_density='25%',
        enable_support='0',
        brim_type='no_brim' if logo else 'outer_only',
        brim_width='8',
        brim_object_gap='0.15',
        initial_layer_speed=['25'] * 3,
        initial_layer_infill_speed=['40'] * 3,
        outer_wall_speed=['60'] * 3,
        inner_wall_speed=['90'] * 3,
        top_surface_speed=['50'] * 3,
    )
    label = 'Track' if base else 'Inlay' if logo else 'Parts'
    if base:
        # Let Studio span each closed track from cheek to cheek.
        process.update(bridge_angle='0', bridge_speed=['30'] * 3)
    if part in ('compact-lid', 'compact-lid-outline'):
        # The outline needs a different angle to avoid following the groove.
        outline = part == 'compact-lid-outline'
        label = 'Outline' if outline else 'Lid'
        process.update(bridge_angle='17' if outline else '154', bridge_speed=['30'] * 3)
    process.update({'name': f'Mariko {label} 0.20 @BBL H2S', 'from': 'user', 'inherits': PROCESS})
    filament.update(
        {
            'name': 'Mariko PolyLite ASA @BBL H2S 0.4 nozzle',
            'from': 'user',
            'inherits': FILAMENT,
            'filament_vendor': ['Polymaker'],
        }
    )
    if part in ('keyed-standard', 'keyed-outline'):
        # The keyed bench set uses the ordinary H2S process and the same
        # ASA spool settings. Preserve bed adhesion and lid bridge direction.
        process = preset(profiles / 'process', PROCESS)
        process.update(curr_bed_type=PLATE, brim_type='outer_only', brim_object_gap='0.15',
                       name='Mariko Standard 0.20 @BBL H2S', inherits=PROCESS)
        process['from'] = 'user'
        if part == 'keyed-outline':
            process.update(name='Mariko Standard Outline 0.20 @BBL H2S',
                           bridge_angle='17', bridge_speed=['30'] * 3)
    return machine, filament, process


def on_bed(model):
    mesh = tm.load_mesh(model)
    assert mesh.is_volume and mesh.body_count == 1
    if model.stem == 'compact-p105-rail':
        mesh.apply_transform(tm.transformations.rotation_matrix(-np.pi / 4, [0, 0, 1]))
    mesh.apply_translation([170, 160, mesh.extents[2] / 2] - mesh.bounds.mean(axis=0))
    return mesh


def layout(folder, name):
    if name == FIT or name in B14_PLATES:
        items = B14_PLATES[name] if name in B14_PLATES else {'compact-'+key: xy for key, xy in TRIALS.items()}
        for part, (x, y) in sorted(items.items()):
            model = folder / f'{part}.stl'
            yield model, on_bed(model).apply_translation([x - 170, y - 160, 0])
    else:
        model = folder / (name + '.stl')
        yield model, on_bed(model)


def project_path(name):
    # Keep the service-end sample and the case bases together.
    if name == 'base-b14' or name in B14_PLATES or name in {compact.FILES[key] for key in (*compact.BASES, 'port-test')}:
        return LEGACY / 'r16' / (name + '.3mf')
    folder = OUT if name == 'compact-track-test' else LEGACY
    return folder / (name + '.3mf')


def studio_command(work):
    (work / 'config').mkdir(parents=True, exist_ok=True)
    return [
        'flatpak',
        'run',
        APP,
        '--datadir',
        str(work / 'config'),
        '--orient',
        '0',
        '--arrange',
        '0',
        '--outputdir',
        str(work),
    ]


def export_project(work, profiles, name, profile, models, *, presets=None):
    cmd = studio_command(work)
    for obj in presets or settings(profiles, profile):
        (work / (obj['type'] + '.json')).write_text(json.dumps(obj))
    paths = []
    for model, placed in models:
        placed.export(work / model.name)
        paths.append(str(work / model.name))
    subprocess.run(
        cmd
        + [
            '--load-settings',
            f'{work}/machine.json;{work}/process.json',
            '--load-filaments',
            str(work / 'filament.json'),
            '--export-3mf',
            name + '.3mf',
            *paths,
        ],
        cwd=work,
        check=True,
    )


def slice_project(work, name):
    cmd = studio_command(work)
    subprocess.run(cmd + ['--slice', '0', str(work / (name + '.3mf'))], cwd=work, check=True)


def write_project(work, profiles, mesh, name, check_only):
    if check_only:
        work.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(project_path(name), work / (name + '.3mf'))
    else:
        export_project(work, profiles, name, name, layout(mesh, name))
    slice_project(work, name)


def geometry(folder):
    """Override only the ASA webs. Use the same gauges as the original compact assembly."""
    for key, name in compact.FILES.items():
        shutil.copyfile(compact.compact_path(key), folder / (name + '.stl'))
    for model in (STL / 'solar').glob('p105-*.stl'):
        shutil.copyfile(model, folder / ('compact-' + model.name))
    for model in (STL / 'case').glob('logo-*.stl'):
        shutil.copyfile(model, folder / model.name)
    for part in compact.ASA_PARTS:
        subprocess.run(
            [
                os.getenv('OPENSCAD', 'openscad'),
                '--hardwarnings',
                '--export-format',
                'binstl',
                '-D',
                'asa_webs=true',
                '-D',
                f'part="{part}"',
                '-o',
                folder / f'compact-{part}.stl',
                ROOT / 'src/sensor_box.scad',
            ],
            check=True,
        )
    models = compact.load(folder)
    for angle in BEAMS:
        beam = compact.shift(beam_mesh(models, 0, angle), compact.RISE)
        # Upper pilot starts 6 mm above the inclined plane and ends 7.5 mm below it.
        filled(beam, p105.fit(cylinder(2.5, -9.49, -7.51, -18, 0), angle), 'upper pilot floor')
        clear(beam, p105.fit(cylinder(2.6, -7.49, 6, -18, 0), angle), 'upper pilot depth')
    for x, y in [(46.5, s * 70.5) for s in (-1, 1)] + list(corners(70.5, 46.5)):
        filled(models['carrier'], cylinder(3.6, 0.01, 1.49, x, y), 'retainer floor')
        clear(models['carrier'], cylinder(3.6, 1.51, 7, x, y), 'retainer clearance')
    p105.check_plate(p105.adapter())
    compact.check(models)
    shutil.copyfile(ROOT / 'stl/rak-cage.stl', folder / 'rak-cage.stl')
    shutil.copyfile(ROOT.parent / 'rak-angle/rak-angle.stl', folder / 'rak-angle.stl')


def extrusions(gcode, start_z, end_z):
    """Read XY extrusion moves and feature labels from Studio's relative-E output."""
    x = y = z = 0
    feature = ''
    with gcode.open() as lines:
        for line in lines:
            if line.startswith('; Z_HEIGHT:'):
                z = round(float(line.split()[2]), 2)
                if z > end_z:
                    break
            if z < start_z:
                continue
            if line.startswith('; FEATURE:'):
                feature = line.split(': ', 1)[1].strip()
            if not line.startswith(('G1 X', 'G1 Y', 'G2 X', 'G3 X')):
                continue
            p = dict(re.findall(r'([XYE])([-0-9.]+)', line))
            u, v = x, y
            x, y = float(p.get('X', x)), float(p.get('Y', y))
            if float(p.get('E', 0)) > 0:
                yield z, feature, u, v, x, y


def check_logo_paths(gcode, centre=(170, 160), *, outline=False):
    """Measure unsupported spans on the first layer covering the logo."""
    mesh = on_bed(compact.compact_path('lid-outline' if outline else 'lid'))
    layer, below = (.6, .3) if outline else (1., .7)
    mesh.apply_translation([centre[0] - 170, centre[1] - 160, 0])
    solid = md.Manifold(
        md.Mesh64(np.ascontiguousarray(mesh.vertices), np.ascontiguousarray(mesh.faces, dtype=np.uint64))
    )
    longest = 0
    for _, feature, u, v, x, y in extrusions(gcode, layer, layer):
        length = np.hypot(x - u, y - v)
        if feature != 'Bridge' or length < 1:
            continue
        if not np.all((mesh.bounds[0, :2] <= (x,y)) & ((x,y) <= mesh.bounds[1, :2])):
            continue  # Another object on the plate.
        # Project onto the preceding layer. Count only air between solid islands.
        hits = solid.ray_cast([u, v, below], [x, y, below])
        if not hits and solid.ray_cast([u, v, below], [u, v, -.1]):
            continue  # Entire stroke is over solid plastic.
        start = 0
        for hit in hits:
            if np.dot(hit.normal, [x - u, y - v, 0]) > 0:
                start = hit.distance
            else:
                longest = max(longest, length * (hit.distance - start))
                start = None
        if start is not None:
            longest = max(longest, length * (1 - start))
    print(f'Longest projected bridge over the tree: {longest:.2f} mm')
    assert 0 < longest < (10 if outline else 30), longest


def check_track_bridges(gcode, centres):
    """Check both landings across the 8.3 mm pocket or its 11.6 mm flat."""
    lip = list(extrusions(gcode, 50.4, 50.4))
    paths = list(extrusions(gcode, 52.8, 52.8))
    for cx, cy in centres:
        # First layer over the shank must land on both sides of the V.
        spans = [x-cx for _, feature, u, v, x, y in lip
                 if feature == 'Bridge' and cx-8.5 < x < cx-3.3 and abs(u-x) <= .1
                 and min(v,y) <= cy-3 and max(v,y) >= cy+3]
        assert spans and min(spans) < -6 and max(spans) > -5.8, (gcode, cx, cy, spans)
        crossings = []
        for _, feature, u, v, x, y in paths:
            if feature != 'Bridge' or abs((u+x)/2-cx) > 4 or abs((v+y)/2-cy) > 4:
                continue
            if np.hypot(x-u, y-v) < 8:
                continue
            # The new lip gives Studio a nearer landing along X. Check
            # at least 0.1 mm beyond each pocket edge in either direction.
            if abs(v-y) <= .1 and min(u,x) <= cx-3.4 and max(u,x) >= cx+5.1:
                crossings.append(('X',y-cy))
            elif abs(u-x) <= .1 and min(v,y) <= cy-6 and max(v,y) >= cy+6:
                crossings.append(('Y',x-cx))
            else:
                raise ValueError(f'{gcode}: check bridge landing near {cx,cy}')
        assert len({axis for axis,_ in crossings}) == 1, (gcode, cx, cy)
        offsets = [offset for _,offset in crossings]
        assert min(offsets) < -2 and max(offsets) > 3, (gcode, cx, cy)


def check_stop_paths(gcode, centre=(170, 160)):
    """Check the two bearing roofs and four narrow midpoint returns in the base."""
    returns = set()
    roof_layers = set()
    # The shell centre is 15 mm outboard of its bounding-box centre.
    cx, cy = centre[0] + 15, centre[1]
    check_track_bridges(gcode, [(cx-60.5, cy+dy) for dy in (-37.5, 37.5)])
    for z, feature, u, v, x, y in extrusions(gcode, 52.8, 69.8):
        u, v, x, y = u - cx, v - cy, x - cx, y - cy
        if z <= 62.6 and -69 < x < -53 and 20.5 < abs(y) < 54.5:
            if feature == 'Sparse infill':
                raise ValueError(f'{gcode}: sparse material in stop at {x, y, z}')
            roof_layers.add((y > 0, z))
        if 64 <= z <= 69.8:
            for axis, a, b, c, d, edge in [('X', x, u, y, v, 61), ('Y', y, v, x, u, 85.5)]:
                if c * d <= 0 and c != d:
                    r = a + (b - a) * c / (c - d)
                    if edge - 0.6 < abs(r) < edge:
                        returns.add((axis, r > 0, z))
    assert len(roof_layers) == 2 * 50, (gcode, len(roof_layers))
    assert len(returns) == 4 * 30, (gcode, len(returns))


def verify(project, mesh, profiles):
    verify_models(project, profiles, project.stem, layout(mesh, project.stem))


def verify_models(project, profiles, profile, models, *, presets=None):
    """Cross-check embedded presets and the printable meshes before release."""
    from xml.etree import ElementTree as ET

    from scipy.spatial import cKDTree

    with ZipFile(project) as archive:
        assert archive.testzip() is None
        config = json.loads(archive.read('Metadata/project_settings.config'))
        machine, filament, process = presets or settings(profiles, profile)
        assert config['printer_settings_id'] == machine['name']
        assert config['curr_bed_type'] == PLATE and config['nozzle_diameter'] == ['0.4']
        assert config['filament_settings_id'] == [filament['name']]
        assert config['print_settings_id'] == process['name']
        if profile in ('compact-lid', 'compact-lid-outline', 'keyed-outline') or process['top_shell_layers'] == '90':
            assert config['bridge_angle'] == process['bridge_angle']
            assert config['bridge_speed'] == process['bridge_speed']
        for source, keys in [
            (
                filament,
                (
                    'filament_type nozzle_temperature nozzle_temperature_initial_layer '
                    'textured_plate_temp textured_plate_temp_initial_layer chamber_temperatures '
                    'filament_max_volumetric_speed fan_min_speed fan_max_speed filament_density'
                ),
            ),
            (
                process,
                (
                    'wall_generator wall_loops layer_height top_shell_layers bottom_shell_layers '
                    'brim_type sparse_infill_density sparse_infill_pattern enable_support'
                ),
            ),
        ]:
            for key in keys.split():
                assert config[key] == source[key], (project, key, config[key], source[key])
        xml = ET.fromstring(archive.read('3D/3dmodel.model'))
        components = xml.findall('.//{*}component')
        items = xml.findall('.//{*}item')
        for (model, expected), component, item in zip(
            models, components, items, strict=True
        ):
            assert item.get('printable') == '1'
            path = next(v for k, v in component.attrib.items() if k.endswith('}path'))
            obj = ET.fromstring(archive.read(path.lstrip('/')))
            vertices = np.array([[float(v.get(k)) for k in 'xyz'] for v in obj.iterfind('.//{*}vertex')])
            for elem in (component, item):
                transform = np.fromstring(elem.get('transform'), sep=' ').reshape(4, 3)
                vertices = vertices @ transform[:3] + transform[3]
            triangles = [[int(t.get(k)) for k in ('v1', 'v2', 'v3')] for t in obj.iterfind('.//{*}triangle')]
            actual = tm.Trimesh(vertices, triangles, process=False)
            assert actual.is_volume and len(actual.faces) == len(expected.faces), model
            for a, b in ((expected, actual), (actual, expected)):
                delta = cKDTree(a.triangles_center).query(b.triangles_center)[0]
                assert delta.max() < 0.001, (model, delta.max())


def inspect_slice(work, name, *, mini=False, centre=None):
    result = json.loads((work / 'result.json').read_text())
    assert result['return_code'] == 0, result['error_string']
    (plate,) = result['sliced_plates']
    expected = {f'compact-{key}.stl' for key in TRIALS} if name == FIT else {name + '.stl'}
    if name in B14_PLATES:
        expected = {key+'.stl' for key in B14_PLATES[name]}
    row = plate_estimate(plate, name, expected)
    if name == 'base-b14' or name in [compact.FILES[key] for key in compact.BASES]:
        check_stop_paths(work / 'plate_1.gcode')
    cx, cy = centre or ((90, 90) if mini else (170, 160))
    if name == 'rak-cage':
        check_track_bridges(work / 'plate_1.gcode', [(cx-42.5, cy+dy) for dy in (-37.5, 37.5)])
    if name == 'compact-track-test':
        check_track_bridges(work / 'plate_1.gcode', [(cx, cy)])
    if name in ('compact-lid', 'compact-lid-outline'):
        check_logo_paths(work / 'plate_1.gcode', outline=name == 'compact-lid-outline')
    return row


def plate_estimate(plate, name, expected):
    (spool,) = plate['filaments']
    assert sorted(obj['name'] for obj in plate['objects']) == sorted(expected)
    assert not plate['warning_message'], (name, plate['warning_message'])
    assert not any('Support' in key for key in plate['feature_type_times'])
    assert plate['total_predication'] > 0 and spool['total_used_g'] > 0
    return (name, round(spool['total_used_g'], 1), round(plate['total_predication'] / 60))


def profile_files(profiles):
    """Keep user presets small. All motion and start/end code comes from Bambu Studio."""
    for example in ['compact-four', 'compact-shoe', 'compact-lid', 'compact-lid-outline', 'logo-inlay']:
        _, filament, process = settings(profiles, example)
        for item in [filament, process] if example == 'compact-four' else [process]:
            parent = preset(profiles / item['type'], item['inherits'])
            delta = {k: v for k, v in item.items() if parent.get(k) != v}
            delta.update(
                type=item['type'], instantiation='true', version='02.09.02.62', compatible_printers=[MACHINE]
            )
            yield item['name'] + '.json', json.dumps(delta, indent=4) + '\n'


def jobs(mesh):
    return [FIT, *sorted(f.stem for f in mesh.glob('*.stl'))]


def release(mesh, work, profiles, check_only=False):
    rows = []
    projects = []
    for name in jobs(mesh):
        folder = work / name
        project = folder / (name + '.3mf')
        verify(project, mesh, profiles)
        rows.append(inspect_slice(folder, name))
        projects.append(project)
    presets = dict(profile_files(profiles))
    reinforced = {compact.FILES[key] + '.stl': compact.compact_path(key, reinforced=True)
                  for key in compact.ASA_PARTS}
    if check_only:
        # Compare the released STLs with the same projects as the fresh renders.
        with tempfile.TemporaryDirectory() as scratch:
            for filename, path in reinforced.items():
                shutil.copyfile(path, Path(scratch) / filename)
                verify(project_path(Path(filename).stem), Path(scratch), profiles)
        for filename, data in presets.items():
            assert json.loads((OUT / filename).read_text()) == json.loads(data), filename
        expected = {project_path(p.stem) for p in projects}
        assert {p for p in expected if p.parent == LEGACY} == set(LEGACY.glob('*.3mf'))
        assert all(p.is_file() for p in expected)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, path in reinforced.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(mesh / filename, path)
    for project in projects:
        dest = project_path(project.stem)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(project, dest)
    for filename, data in presets.items():
        (OUT / filename).write_text(data)
    with (LEGACY / 'estimates.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['Project', 'Grams per print', 'Minutes per print'])
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true', help='Re-slice existing H2S projects')
    parser.add_argument('--jobs', type=int, default=1)
    args = parser.parse_args()
    install = subprocess.check_output(['flatpak', 'info', '--show-location', APP], text=True)
    profiles = Path(install.strip()) / 'files/share/BambuStudio/profiles/BBL'
    with tempfile.TemporaryDirectory(dir=Path.home() / '.cache') as temp:
        work = Path(temp)
        mesh = work / 'mesh'
        mesh.mkdir()
        geometry(mesh)

        def build(name):
            write_project(work / name, profiles, mesh, name, args.check_only)
            print('Sliced', name, flush=True)

        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(build, jobs(mesh)))
        release(mesh, work, profiles, args.check_only)


if __name__ == '__main__':
    main()
