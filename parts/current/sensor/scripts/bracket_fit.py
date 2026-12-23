"""Export and gauge the printed stand-in for the compact welded bracket."""
import argparse
from collections import Counter
import os
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree
import trimesh as tm

import build as b
import clamp
import compact as c

PARTS = ('centre', 'end', 'plate', 'stud', 'nut', 'clamp-plate', 'check', 'pin')
OUTPUT = b.ROOT / 'stl' / 'bracket-fit'


def render(directory):
    for name in PARTS:
        dest = directory / (name + '.stl')
        subprocess.run([os.getenv('OPENSCAD', 'openscad'), '--hardwarnings',
                        '-D', f'part="{name}"', '-o', dest,
                        b.ROOT / 'src' / 'bracket_fit.scad'], check=True)
        mesh = tm.load_mesh(dest)
        mesh.apply_translation([0, 0, -mesh.bounds[0, 2]])
        mesh.export(dest)


def spin(mesh, turns, axis=(0, 0, 1)):
    return mesh.copy().apply_transform(tm.transformations.rotation_matrix(
        2 * np.pi * turns, axis))


def fitted_nut(mesh, h):
    # Match the thread phase at distance h from the top of the head.
    return spin(mesh, (h - .1 - 6.38) / 1.5)


def plate_nut(mesh):
    # Top of head at 54.4, plate face at 8. Same 5 mm nut as the clamp.
    return c.shift(spin(fitted_nut(mesh, 41.4), .5, (1, 0, 0)), 13)


def preview_parts():
    """The 18 split kit meshes in plate coordinates, with the nuts seated."""
    parts = {k: tm.load_mesh(OUTPUT / (k + '.stl')) for k in PARTS}
    yield 'Plate_Centre', parts['centre'], '236d68'
    for side, x in enumerate(b.COLUMNS):
        end = spin(parts['end'], .5 if not side else 0)
        yield f'Ends_{side}', c.advance(end, 90 if side else -90), '4f9e91'
        yield f'Strips_{side}', c.advance(parts['clamp-plate'], x, 5, 39.8), '497ca9'
        for i, y in enumerate((20, -10)):
            index = 2 * side + i
            stud = spin(parts['stud'], .5, (1, 0, 0))
            nut = spin(fitted_nut(parts['nut'], 14.6), .5, (1, 0, 0))
            yield f'Studs_{index}', c.advance(stud, x, y, 54.4), 'a6b6c3'
            yield f'Jam_{index}', c.advance(plate_nut(parts['nut']), x, y), 'd55b3d'
            yield f'Nuts_{index}', c.advance(nut, x, y, 39.8), 'e5a02e'
    flat = spin(parts['pin'], .5, (0, 1, 0))
    yield 'Pin_Keeper', c.advance(spin(flat, .25, (1, 0, 0)), -4, -20.8, 29.8), 'c47b36'


def socket_section():
    """Cut the printed trial joint along the bolt axis, through the screw-in end."""
    sample = tm.load_mesh(OUTPUT / 'check.stl')
    bolt = c.shift(spin(tm.load_mesh(OUTPUT / 'stud.stl'), .5, (1, 0, 0)), 54.4)
    nut = plate_nut(tm.load_mesh(OUTPUT / 'nut.stl'))
    window = b.box([22, 10, 18], [0, 5, 7])
    for name, mesh, tint in [('Plate_Socket', sample, '236d68'),
                             ('Jam_Plate', nut, 'd55b3d'),
                             ('Studs_Thread', bolt, 'a6b6c3')]:
        section = tm.boolean.intersection([mesh, window])
        # Convert plate depth to horizontal and show the cut face towards -Y.
        section.apply_transform([[0, 0, 1, -6], [0, 1, 0, 0],
                                 [-1, 0, 0, 0], [0, 0, 0, 1]])
        yield name, section, tint


def check_projects(pieces):
    """Check the actual Bambu plate meshes, including the internal threads."""
    # Translating the thread runout to bed coordinates before binary STL
    # export merges some sub-micron vertex pairs in float32. Derive the
    # second valid topology from the STL, discarding only collapsed faces.
    stud = pieces['stud'].copy()
    remap = np.arange(len(stud.vertices))
    for i, j in cKDTree(stud.vertices).query_pairs(1e-6):
        remap[j] = i
    faces = remap[stud.faces]
    stud.faces = faces[(np.diff(np.sort(faces, axis=1), axis=1) > 0).all(axis=1)]
    stud.remove_unreferenced_vertices()
    assert stud.is_volume
    np.testing.assert_allclose(stud.volume, pieces['stud'].volume, atol=.00001, rtol=0)
    trial = dict(stud=1, nut=2, check=1)
    kit = {'stud':4, 'nut':8, 'clamp-plate':2, 'pin':1}
    for name, counts in [('trial', trial), ('h2s/thread-trial', trial), ('a1/thread-trial', trial),
                         ('kit', dict(kit, centre=1, end=2)),
                         ('a1/bracket-16', dict(kit, plate=1)), ('h2s/bracket-16', dict(kit, plate=1))]:
        with ZipFile(b.ROOT / 'print/bracket-fit' / (name + '.3mf')) as project:
            model = ElementTree.fromstring(project.read('3D/Objects/object_1.model'))
        vertices = [[v.attrib[k] for k in 'xyz'] for v in model.iterfind('.//{*}vertex')]
        faces = [[f.attrib[k] for k in ('v1', 'v2', 'v3')]
                 for f in model.iterfind('.//{*}triangle')]
        mesh = tm.Trimesh(np.asarray(vertices, float), np.asarray(faces, int), process=False)
        found = Counter()
        for body in mesh.split(only_watertight=False):
            np.testing.assert_allclose(body.bounds[0, 2], mesh.bounds[0, 2], atol=.001)
            for key in counts:
                source = pieces[key]
                if key == 'stud' and body.faces.shape == stud.faces.shape:
                    source = stud
                if body.faces.shape != source.faces.shape or not body.is_volume:
                    continue
                # Each copy was translated onto the plate in its STL orientation.
                # A pair of vertices at a thread runout can round to the
                # same nearest neighbour in the 3MF. Check both directions.
                reference = source.vertices - source.bounds.mean(0)
                actual = body.vertices - body.bounds.mean(0)
                if (reference.shape == actual.shape and cKDTree(reference).query(actual)[0].max() < .0001
                        and cKDTree(actual).query(reference)[0].max() < .0001):
                    found[key] += 1
                    break
            else:
                raise ValueError(f'{name}: unrecognised or changed print geometry')
        if found != counts:
            raise ValueError(f'{name}: unexpected part counts {found}')
        print(f'{name}.3mf matches all {sum(found.values())} STL parts.')


def check_pattern(pieces):
    """Match the printed plate pilots and strips to the steel drawing datums."""
    for key in ('plate', 'centre'):
        plate = pieces[key]
        half_width = 105 if key == 'plate' else 82
        np.testing.assert_allclose(plate.extents, [2*half_width, 70, 8], atol=.001)
        for holes, diameter in [(b.POD_TAPS, 2.65), (b.BRIDGE_HOLES, 8.6)]:
            for u, v in holes:
                x, y = u-105, v-35
                if abs(x) < half_width:
                    check_bore(plate, diameter, x, y)
    for y in (-25, 0, 25):
        check_bore(pieces['end'], 8.6, 0, y)
    strip = pieces['clamp-plate']
    np.testing.assert_allclose(strip.extents, [30, 60, 3], atol=.001)
    for z in b.ROWS:
        check_bore(strip, 11, 0, z-np.mean(b.ROWS))


def check_bore(mesh, diameter, x, y):
    for delta, test in [(-.05, b.clear), (.05, b.blocked)]:
        test(mesh, b.cylinder(diameter+delta, -1, 9, x, y), 'printed bore')


def check(directory):
    pieces = {k: tm.load_mesh(directory / (k + '.stl')) for k in PARTS}
    for name, part in pieces.items():
        if not part.is_volume or part.body_count != 1:
            raise ValueError(name + ' must be one watertight solid')
        np.testing.assert_allclose(part.bounds[0, 2], 0, atol=.001)

    check_pattern(pieces)
    if directory == OUTPUT:
        check_projects(pieces)

    stud = pieces['stud']
    # Spin the bolt out through the plate on its smaller 1.25 mm helix.
    sample = c.shift(spin(pieces['check'], .5, (1, 0, 0)), 54.4)
    for travel in np.linspace(0, 7.8125, 51):
        moved = c.shift(spin(stud, -travel / 1.25), -travel)
        b.clear(moved, sample, 'plate thread travel')
    b.blocked(stud, c.shift(sample, -.2), 'shoulder stop')
    b.blocked(stud, c.shift(sample, .625), 'plate thread retention')
    tip = stud.vertices[stud.vertices[:, 2] > 46.41, :2]
    bore = np.linalg.norm(pieces['nut'].vertices[:, :2], axis=1).min()
    assert np.linalg.norm(tip, axis=1).max() + .4 < bore
    # Check a turn to release and another full turn at the lead-in.
    for start in (14.6, 41.4):
        for h in np.linspace(start, start + 1.5, 9):
            nut = c.shift(fitted_nut(pieces['nut'], h), h)
            b.clear(stud, nut, 'thread engagement')
        b.blocked(stud, spin(nut, .5), 'thread retention')
    print('Plate thread, nut passage and matched thread travel passed.')

    # Transform plate coordinates to the case frame, with the case seated.
    def mounted(m, x=0, y=0, z=0):
        return m.copy().apply_transform(np.array([
            [0, 0, 1, z - 111 - clamp.TAKEUP], [1, 0, 0, x],
            [0, 1, 0, y + 24.6], [0, 0, 0, 1]]))

    centre = mounted(pieces['centre'])
    ends = [mounted(spin(pieces['end'], turn), x)
            for turn, x in ((0, 90), (.5, -90))]
    for end in ends:
        b.clear(centre, end, 'end tabs')
    plate = tm.util.concatenate([centre, *ends])
    np.testing.assert_allclose(plate.bounds, mounted(pieces['plate']).bounds, atol=.001)
    flat = spin(pieces['pin'], .5, (0, 1, 0))
    pin = mounted(spin(flat, .25, (1, 0, 0)), -4, -20.8, 29.8)
    for path in (b.STL / 'case/base.stl', b.STL / 'case/base-four.stl', b.STL / 'rak-cage.stl',
                 b.ROOT / 'keyed/stl/B14.stl', b.ROOT / 'keyed/stl/B16.stl'):
        case = tm.load_mesh(path)
        check_holder(case, pieces, mounted, plate, pin)
        print(f'{path.stem}: both plates, screw-in studs, strips, nuts, pin and travel passed.')


def check_holder(case, pieces, mounted, plate, pin):
    stud = pieces['stud']
    b.clear(case, pin, 'pin seated')
    for column in b.COLUMNS:
        strip = mounted(pieces['clamp-plate'], column, 5, 39.8)
        np.testing.assert_allclose(strip.bounds, c.advance(
            clamp.strip(column), -clamp.TAKEUP).bounds, atol=.001)
        b.clear(case, strip, 'clamped strip')
        b.clear(strip, pin, 'pin past strip')
        b.blocked(case, c.advance(strip, .2), 'pressure contact')
        for row in (-10, 20):
            bolt = mounted(spin(stud, .5, (1, 0, 0)), column, row, 54.4)
            jam = mounted(plate_nut(pieces['nut']), column, row)
            for obstacle in (bolt, strip, case, pin):
                b.clear(jam, obstacle, 'seated plate nut')
            for back in (plate, mounted(pieces['plate'])):
                b.clear(back, jam, 'nut at plate face')
                b.blocked(back, c.advance(jam, -.1), 'nut bearing')
                b.clear(back, bolt, 'shoulder seated')
                b.blocked(back, c.advance(bolt, .625), 'thread retained')
            for obstacle in (strip, pin, case):
                b.clear(obstacle, bolt, 'stud seated')
            b.blocked(case, c.advance(bolt, -.2), 'head contact')
            for gap in (0, clamp.RELEASE):
                h = 14.6 + gap
                nut = fitted_nut(pieces['nut'], h)
                fitted = mounted(spin(nut, .5, (1, 0, 0)), column, row, 54.4 - h)
                for obstacle in (jam, case, pin, c.advance(strip, -gap)):
                    b.clear(obstacle, fitted, 'nut clearance')
            for dz in (0, 5, 15, 30, 45, 65):
                moving = c.advance(case, -clamp.TAKEUP, z=dz)
                b.clear(moving, jam, 'slide past plate nut')
                b.clear(moving, bolt, 'slide past head')
                b.clear(moving, c.advance(strip, -clamp.RELEASE), 'slide past strip')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    if parser.parse_args().check_only:
        check(OUTPUT)
    else:
        with tempfile.TemporaryDirectory() as folder:
            stage = Path(folder)
            render(stage)
            check(stage)
            OUTPUT.mkdir(exist_ok=True)
            for file in stage.glob('*.stl'):
                (OUTPUT / file.name).write_bytes(file.read_bytes())
