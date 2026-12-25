"""Build the separate flat-backed timber accessory and check the current B14/B16 tracks."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import trimesh as tm

HERE = Path(__file__).resolve().parent
SENSOR = HERE.parent
REPO = HERE.parents[3]
OUT = REPO / 'sensor/home-mount'
sys.path[:0] = [str(SENSOR/'scripts'), str(SENSOR/'keyed'), str(SENSOR/'scripts/preview')]
import build as geometry
import h2s
from printer_profiles import BEDS, petg_settings
from bracket_overview import render, COLOURS


# Match the backplate and screw centres in mount.scad.
PLATE_BACK, PLATE_FRONT = -91, -86
SCREW_Y, SCREW_Z = (-20, 20), (18, 43)
PIN_X, PIN_Z = -82, 6


def keeper(dx=0, dz=0, diameter=6):
    """The 6 mm keeper pin or M6 bolt through both case eyes, along Y."""
    pin = tm.creation.cylinder(radius=diameter/2, height=150, sections=96)
    pin.apply_transform(tm.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))
    return pin.apply_translation([PIN_X+dx, 0, PIN_Z+dz])


def fitted(mesh):
    return mesh.copy().apply_translation([PLATE_BACK, 0, -3])


def check(mesh):
    assert mesh.is_volume and mesh.body_count == 1
    assert abs(mesh.bounds[0, 2]) < .001
    assert (mesh.extents[:2] + 16 < 180).all(), '8 mm brim must fit A1 mini'
    mount = fitted(mesh)
    cases = {board: tm.load_mesh(SENSOR/'keyed/stl'/f'{board}.stl')
             for board in ('B14', 'B16')}
    samples = np.linspace(0, 56, 57)
    for board, case in cases.items():
        for lift in samples:
            geometry.clear(mount, case.copy().apply_translation([0, 0, lift]),
                           f'{board}: vertical insertion at {lift:.1f} mm')
        # Test all three constrained motions: down, sideways and away from timber.
        for delta in ([0, 0, -.25], [0, .8, 0], [0, -.8, 0], [1, 0, 0]):
            overlap = geometry.overlap(mount, case.copy().apply_translation(delta))
            assert overlap > .1, (board, delta, overlap)
    # Optional keeper. Seated, the pin runs freely through both case eyes and
    # the mount, across the 0.8 mm fore-aft play of the slider heads. With the
    # pin fitted, the flat roof of the bore stops the pin and box lifting.
    for board, case in cases.items():
        geometry.clear(case, keeper(), board+' eyes and keeper')
    for dx in (-.8, 0, .8):
        geometry.clear(mount, keeper(dx), f'seated keeper at {dx:+.1f} mm')
    geometry.clear(mount, keeper(dz=.7), 'keeper lift play')
    assert geometry.overlap(mount, keeper(dz=1.2)) > .1, 'keeper must stop lift'
    # An oversize 7.5 mm gauge confirms the bore is open across the full width.
    assert geometry.overlap(mount, keeper(diameter=7.5, dz=-.6)) < .001
    timber = geometry.box([25, 100, 160], [PLATE_BACK-12.5, 0, 25])
    geometry.clear(mount, timber, 'flat back and timber')
    geometry.clear(keeper(-.8), timber, 'keeper and timber')
    for board, case in cases.items():
        geometry.clear(case, timber, board+' and timber')
    # A continuous 5 mm backplate: its rear face must touch the timber over
    # the whole rectangle except the four clearance holes.
    rear_area = mount.area_faces[(mount.face_normals[:, 0] < -.999) &
                  (np.abs(mount.triangles_center[:, 0]-PLATE_BACK) < .001)].sum()
    expected_area = 98*58 - 4*np.pi*2.5**2
    assert abs(rear_area-expected_area) < 1, (rear_area, expected_area)
    def along_x_cylinder(diameter, length, x, y, z):
        part = tm.creation.cylinder(radius=diameter/2, height=length, sections=64)
        part.apply_transform(tm.transformations.rotation_matrix(np.pi/2, [0, 1, 0]))
        return part.apply_translation([x, y, z])
    for y in SCREW_Y:
        for z in SCREW_Z:
            # 4 mm shank, 10 mm head/washer envelope and 10 mm driver access.
            shank = along_x_cylinder(4, 30, PLATE_FRONT-15, y, z)
            head = along_x_cylinder(10, 4, PLATE_FRONT+2, y, z)
            driver = along_x_cylinder(10, 100, PLATE_FRONT+54, y, z)
            gauge = along_x_cylinder(4.9, 7, (PLATE_BACK+PLATE_FRONT)/2, y, z)
            for name, part in [('hole gauge', gauge), ('shank', shank),
                               ('head', head), ('driver access before box', driver)]:
                geometry.clear(mount, part, name)
            for board, case in cases.items():
                for lift in samples:
                    geometry.clear(case.copy().apply_translation([0, 0, lift]), head,
                                   board+' sliding past screw head')
            geometry.clear(keeper(), head, 'keeper and screw head')
    return dict(single_watertight_body=True, print_dimensions_mm=mesh.extents.round(3).tolist(),
                b14_b16_insertion_samples_each=len(samples), insertion_travel_mm=56,
                seated_capture_and_top_stop=True, keeper_bore_open_and_stops_lift=True,
                flat_backplate_thickness_mm=5, flat_rear_contact_area_mm2=round(rear_area, 2),
                screw_holes=dict(count=4, diameter_mm=5, horizontal_pitch_mm=40,
                                 vertical_pitch_mm=25, from_left_mm=[29,69],
                                 from_bottom_mm=[21,46], checked_shank_mm=4,
                                 checked_head_and_driver_diameter_mm=10, checked_head_height_mm=4),
                timber_and_screw_clearance=True, fits_a1_mini_with_8mm_brim=True), cases, timber


def preview(mesh, cases, timber):
    # The existing engineering renderer expects Y up.
    def upright(m):
        return m.copy().apply_transform([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]])
    COLOURS.update(mount=(47,140,136), timber=(175,159,128), keeper=(214,150,40))
    from PIL import Image, ImageDraw, ImageFont
    from io import BytesIO
    sheet = Image.new('RGB', (2400, 940), 'white')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 25)
    small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    mount = fitted(mesh)
    views = [([(upright(mount), 'mount')], 38, 'One piece / two integral sliders'),
             ([(upright(mount), 'mount'), (upright(timber), 'timber'), (upright(keeper()), 'keeper'),
               (upright(cases['B16']), 'shell')], 38, 'On upright timber / optional 6 mm keeper'),
             ([(upright(mount), 'mount'), (upright(keeper()), 'keeper')], 215,
              'Flat back / four 5 mm screw holes')]
    for i, (items, yaw, label) in enumerate(views):
        picture = Image.open(BytesIO(base64.b64decode(render(items, yaw, 22, (780, 730)))))
        sheet.paste(picture, (10+i*800, 90))
        draw.text((30+i*800, 48), label, fill='#193d40', font=font)
    draw.text((30, 850), '75 mm slider centres  |  98 mm wide  |  58 mm high  |  four wood screws',
              fill='#193d40', font=font)
    draw.text((30, 897), 'Lower box onto sliders; a 6 mm pin through the case eyes stops lift. CAD fit checked; physical fit pending.',
              fill='#435456', font=small)
    sheet.save(OUT/'preview.png')


def projects(mesh, work):
    location = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(location.strip())/'files/share/BambuStudio/profiles/BBL'
    results = {}
    for printer, label in [('h2s', 'H2S'), ('a1', 'A1'), ('mini', 'A1-mini')]:
        name = 'Home-pole-mount-'+label
        folder = work/printer
        folder.mkdir()
        settings = (h2s.settings(profiles, 'keyed-standard') if printer=='h2s'
                    else petg_settings(profiles, printer))
        settings[2].update(wall_loops='5', top_shell_layers='6', bottom_shell_layers='6',
                           sparse_infill_pattern='gyroid', sparse_infill_density='30%',
                           enable_support='0', brim_type='outer_only', brim_width='8',
                           brim_object_gap='0.15')
        centre = np.array(BEDS[printer])/2
        placed = mesh.copy().apply_translation([*centre, mesh.extents[2]/2]-mesh.bounds.mean(0))
        models = [(Path(name+'.stl'), placed)]
        with (folder/'build.log').open('w') as log:
            # Bambu's command-line output is verbose; preserve it with the slices.
            saved = os.dup(1)
            try:
                sys.stdout.flush()
                os.dup2(log.fileno(), 1)
                h2s.export_project(folder, profiles, name, 'home-pole', models, presets=settings)
                h2s.verify_models(folder/(name+'.3mf'), profiles, 'home-pole', models, presets=settings)
                h2s.slice_project(folder, name)
            finally:
                os.dup2(saved, 1)
                os.close(saved)
        row = h2s.inspect_slice(folder, name, centre=centre.tolist())
        project = folder/(name+'.3mf')
        shutil.copyfile(project, OUT/project.name)
        results[printer] = dict(file=project.name, grams=row[1], minutes=row[2],
                                no_supports_or_plate_warnings=True,
                                project_sha256=hashlib.sha256(project.read_bytes()).hexdigest())
        print(printer, results[printer], flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    parser.add_argument('--work', type=Path)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    stl = OUT/'Home-pole-mount.stl'
    if not args.check_only:
        subprocess.run([os.getenv('OPENSCAD', 'openscad'), '--hardwarnings', '--export-format',
                        'binstl', '-o', str(stl), str(HERE/'mount.scad')], check=True)
    mesh = tm.load_mesh(stl)
    report, cases, timber = check(mesh)
    print(json.dumps(report, indent=2), flush=True)
    if args.check_only:
        return
    preview(mesh, cases, timber)
    work = args.work or Path(tempfile.mkdtemp(prefix='mariko-home-', dir=Path.home()/'.cache'))
    work.mkdir(parents=True, exist_ok=True)
    report['printers'] = projects(mesh, work)
    report['stl_sha256'] = hashlib.sha256(stl.read_bytes()).hexdigest()
    report['limits'] = 'CAD and slicing only; printed fit, screw anchorage, strength and outdoor loading untested.'
    (HERE/'validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print('Build and slice records:', work)


if __name__ == '__main__':
    main()
